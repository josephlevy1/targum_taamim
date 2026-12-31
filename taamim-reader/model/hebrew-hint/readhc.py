# read Hebrew and Targum words from the ink on chosen pages and pair them within each verse (no training)
import os,sys,pickle,json
os.environ['OMP_NUM_THREADS']='1'
import numpy as np,cv2,torch,torch.nn.functional as F
from multiprocessing import Pool
import cutp; from cutp import L,RG,SC,crop,cons,segment,ctr,AI
import train as T, btrain as B
CL2=T.CL+cutp.NEW; H,W=70,68; MM=None
@torch.no_grad()
def page(p):
    global MM
    m=cutp.net()
    if MM is None: MM=B.wide(); MM(torch.zeros(2,1,H,W)); MM.load_state_dict(torch.load('bm_mwide.pt',map_location='cpu',weights_only=True)); MM.eval()
    R0=pickle.load(open(f'pre/{p}.pkl','rb')); X=[];meta=[]
    for ci,pos,rg,rate in RG[p]:
        r,pk,P,_=R0[ci]; bn=(r>int(.45*255)).astype(np.uint8); G=cv2.resize(r,None,fx=1/SC,fy=1/SC,interpolation=cv2.INTER_AREA)
        for i,(a,b) in rg.items():
            im,top=cons(bn,pk[i],P); y=pk[i]-top+3
            R=np.pad(im,((40,40),(0,0)))[y+40-int(24*SC):y+40+int(24*SC)]; R=(cv2.resize(R.astype(np.float32),None,fx=1/SC,fy=1/SC,interpolation=cv2.INTER_AREA)>.5).astype(np.uint8)[:46]
            R=np.pad(R,((0,46-R.shape[0]),(30,30))); n=R.shape[1]-60; xx=np.arange(0,n,2); xs=np.nonzero(im.sum(0))[0]
            if len(xs)<5: continue
            lp=np.repeat(F.log_softmax(m(torch.tensor(np.stack([R[3:43,x+13:x+47] for x in xx]),dtype=torch.float32)[:,None]),1).numpy(),2,0)
            lo,hi=max(0,xs[0]-2),min(im.shape[1],xs[-1]+3); N=hi-lo; idx=[AI[l['c']] for l in L[a:b]]; n=len(lp)
            def score(ii,kk):
                j=np.arange(kk,N+1); x1=hi-(j-kk); x0=hi-j; c=np.clip((x0+x1)/2/SC if kk/SC<=40 else x1/SC-14,0,n-1).astype(int); return np.minimum(-lp[c,idx[ii]],6)*1.2
            q=segment(im,L[a:b],score)
            if not q: continue
            v=[float(lp[min(n-1,max(0,int(ctr(x0,x1,SC)))),AI[L[j]['c']]]) for (x0,x1),j in zip(q[0],range(a,b))]
            if np.mean(v)<=-1.0: continue
            for (x0,x1),j,s in zip(q[0],range(a,b),v): X.append(crop(G,dict(x0=int(x0/SC),x1=int(x1/SC),y=int((pk[i]+3)/SC)))); meta.append((j,s,ci,int(pk[i]),int(x0),int(x1)))
    if not X: return p,[]
    X=torch.tensor(np.stack(X))[:,None]; q=torch.stack([F.softmax(MM(X[:,:,6:6+H,6+d:6+d+W].float()/255),1) for d in(-2,0,2)]).mean(0); c,k=q.max(1)
    np.savez(f'hc/{p}.npz',X=(X.numpy()[:,0]).astype(np.uint8),j=np.array([t[0] for t in meta]))
    return p,[(*t,b) for t,b in zip(meta,q.numpy().astype(np.float16))]
if __name__=='__main__':
    with Pool(4) as P: D=dict(P.imap_unordered(page,eval(sys.argv[1])))
    pickle.dump(D,open('read_tmp.pkl','wb')); print(sum(map(len,D.values())))
