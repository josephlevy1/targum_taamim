import torch,numpy as np,json,cv2,pickle,sys,torch.nn.functional as F
import train as T
from train import CL,CI,lab,crop,net,UP,DN,HW
from valign import loadv
SC=1.17; PG=list(range(60,76)); FOLDS=[PG[i::4] for i in range(4)]
def data():
    L=loadv(); res=[q for q in json.load(open('vsegs.json'))]; C=pickle.load(open('vcols.pkl','rb')); G={}
    for (p,ci),(r,b,pk,P) in C.items(): G[f'v{p}_{ci}']=(cv2.resize(r,None,fx=1/SC,fy=1/SC,interpolation=cv2.INTER_AREA)*255).astype(np.uint8)
    X=np.stack([crop(G[q['p']],dict(x0=int(q['x0']/SC),x1=int(q['x1']/SC),y=int((q['y']+3)/SC))) for q in res])
    return L,res,torch.tensor(X)[:,None],torch.tensor([lab(L[q['k']]) for q in res]),np.array([L[q['k']]['lang']=='he' for q in res]),np.array([int(q['p'][1:3]) for q in res])
def good(res):
    # drop lines whose letters do not sit on the page as expected
    from collections import defaultdict
    d=defaultdict(list)
    for q in res: d[(q['p'],q['i'])].append(q['lp'])
    return np.array([np.mean(d[(q['p'],q['i'])])>-1.2 for q in res])
def fit(X,Y,ep=45,seed=0):
    torch.manual_seed(seed); np.random.seed(seed); m=net(len(CL)); m(X[:2,:,6:-6,6:-6].float()/255); opt=torch.optim.AdamW(m.parameters(),2e-3,weight_decay=1e-2)
    N0=torch.nonzero(Y==0)[:,0];N1=torch.nonzero(Y>0)[:,0]; k0=min(len(N0),int(len(N1)*1.1)); st=ep*((len(N1)+k0+127)//128); sch=torch.optim.lr_scheduler.OneCycleLR(opt,4e-3,total_steps=st)
    for e in range(ep):
        m.train(); P=torch.cat([N1,N0[torch.randperm(len(N0))[:k0]]]); P=P[torch.randperm(len(P))]
        for j in P.split(128):
            dx,dy=np.random.randint(3,10),np.random.randint(3,10); x=X[j][:,:,dy:dy+UP+DN,dx:dx+2*HW].float()/255
            x=(x*(.7+.6*torch.rand(len(x),1,1,1))+.04*torch.randn_like(x)).clamp(0,1)
            l=F.cross_entropy(m(x),Y[j],label_smoothing=.05); opt.zero_grad(); l.backward(); opt.step(); sch.step()
    return m.eval()
@torch.no_grad()
def pred(m,X): return torch.cat([torch.stack([F.softmax(m(x[:,:,6:6+UP+DN,6+d:6+d+2*HW].float()/255),1) for d in(-2,0,2)]).mean(0) for x in X.split(512)])
if __name__=='__main__':
    import time
    f=int(sys.argv[1]); torch.set_num_threads(int(sys.argv[2]) if len(sys.argv)>2 else 4); torch.set_flush_denormal(True); t=time.time()
    L,res,X,Y,he,pg=data(); g=good(res); te=np.isin(pg,FOLDS[f]); tr=torch.tensor(np.nonzero(~te&he&g)[0]); m=fit(X[tr],Y[tr],seed=f); i=np.nonzero(te)[0]
    np.savez(f'vf{f}.npz',i=i,p=pred(m,X[torch.tensor(i)]).numpy()); torch.save(m.state_dict(),f'vm{f}.pt'); print('train',len(tr),'sec',round(time.time()-t))
