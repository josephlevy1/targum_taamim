import torch,torch.nn as nn,torch.nn.functional as F,numpy as np,json,sys
from cut import *
CL=['NONE','TIPEHA','MERKHA','MUNAH','ZAQEF_QATAN','ETNACHTA','PASHTA','QADMA','MAHAPAKH','REVIA','TEVIR','DARGA','GERESH','ZAQEF_GADOL','TELISHA_QETANA','OTHER']
CI={c:i for i,c in enumerate(CL)}; CI['METEG']=CI['MERKHA']  # same printed stroke
UP,DN,HW=32,38,34
def lab(l):
    m=[x for x in l['m'] if x!='SOF_PASUK']
    if m: return CI.get(m[0],CI['OTHER'])
    if '\u05bd' in l['nq']: return CI['METEG']
    return 0
def crop(r,q,pad=6):
    R=np.pad(r,((60,60),(60,60))); x=(q['x0']+q['x1'])//2+60
    if q['x1']-q['x0']>45: x=q['x1']-20+60   # stretched letters: marks sit near the right-hand body
    y=q['y']+60
    return R[y-UP-pad:y+DN+pad,x-HW-pad:x+HW+pad]
def net(nc):
    def b(i,o): return [nn.Conv2d(i,o,3,padding=1,bias=False),nn.BatchNorm2d(o),nn.ReLU(),nn.MaxPool2d(2)]
    return nn.Sequential(*b(1,16),*b(16,32),*b(32,64),nn.Flatten(),nn.Dropout(.25),nn.LazyLinear(96),nn.ReLU(),nn.Dropout(.2),nn.Linear(96,nc))
def fit(X,Y,nc,ep=45,seed=0,w=None):
    torch.manual_seed(seed); m=net(nc); m(X[:2,:,6:-6,6:-6]); opt=torch.optim.AdamW(m.parameters(),2e-3,weight_decay=1e-2)
    N0=torch.nonzero(Y==0)[:,0]; N1=torch.nonzero(Y>0)[:,0]; h=len(N1)+min(len(N0),1100); st=ep*((h+127)//128); sch=torch.optim.lr_scheduler.OneCycleLR(opt,4e-3,total_steps=st)
    for e in range(ep):
        m.train(); P=torch.cat([N1,N0[torch.randperm(len(N0))[:1100]]]); P=P[torch.randperm(len(P))]; n=len(P)
        for i in range(0,n,128):
            j=P[i:i+128]; dx,dy=np.random.randint(0,7)+3,np.random.randint(0,5)+4
            x=X[j][:,:,dy:dy+UP+DN,dx:dx+2*HW]
            if e%2==0:   # imitate the smaller, coarser Targum type
                k=np.random.uniform(.68,.85); z=(F.interpolate(x,scale_factor=float(k),mode='bilinear',align_corners=False)>.5).float(); x=(F.interpolate(z,size=x.shape[2:],mode='bilinear',align_corners=False)>.5).float()
            l=F.cross_entropy(m(x),Y[j],weight=w,label_smoothing=.05); opt.zero_grad(); l.backward(); opt.step(); sch.step()
        if e==0: import time; print('ep0',time.process_time(),flush=True)
    return m.eval()
@torch.no_grad()
def pred(m,X):
    return torch.stack([F.softmax(m(X[:,:,6:6+UP+DN,6+d:6+d+2*HW]),1) for d in(-2,0,2)]).mean(0)
FOLDS=[(6,11,16),(7,12,17),(8,13,18),(9,14,19),(10,15,20)]
def data():
    L=load(); res=json.load(open('segs2.json')); ls={p:lines(p) for p in B}; X=torch.tensor(np.stack([crop(ls[q['p']][0],q) for q in res]),dtype=torch.float32)[:,None]
    Y=torch.tensor([lab(L[q['k']]) for q in res]); return L,ls,res,X,Y
if __name__=='__main__':
    f=int(sys.argv[1]); torch.set_num_threads(4); torch.set_flush_denormal(True); np.random.seed(f)
    L,ls,res,X,Y=data(); pg=np.array([q['p'] for q in res]); te=np.isin(pg,FOLDS[f]); tr=torch.tensor(np.nonzero(~te)[0])
    cnt=torch.bincount(Y[tr],minlength=len(CL)).float(); w=(cnt.clamp(min=5)/cnt.max())**-.35; w/=w.mean()
    m=fit(X[tr],Y[tr],len(CL),seed=f,w=None); torch.save(m.state_dict(),f'm{f}.pt'); i=np.nonzero(te)[0]
    np.savez(f'f{f}.npz',i=i,p=pred(m,X[torch.tensor(i)]).numpy())
