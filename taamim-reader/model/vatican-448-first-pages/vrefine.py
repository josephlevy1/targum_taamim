import torch,numpy as np,json,cv2,pickle,time,torch.nn.functional as F
import cut; from cut import segment
from refine import pairs,fitl,ctr,AI
from valign import loadv,cons
torch.set_num_threads(4); torch.set_flush_denormal(True); torch.manual_seed(0); SC=1.17
L=loadv(); C=pickle.load(open('vcols.pkl','rb')); rg=json.load(open('vrg.json')); bank={}; t=time.time()
for k,i,a,b in rg:
    if not 5<=b-a<=34: continue
    p,ci=k[1:].split('_'); r,bn,pk,P=C[(int(p),int(ci))]; im,top=cons(bn,pk[i],P); y=pk[i]-top+3
    R=np.pad(im,((40,40),(0,0)))[y+40-int(24*SC):y+40+int(24*SC)]; R=(cv2.resize(R.astype(np.float32),None,fx=1/SC,fy=1/SC,interpolation=cv2.INTER_AREA)>.5).astype(np.uint8)[:46]
    R=np.pad(R,((0,46-R.shape[0]),(30,30))); bank[(k,i)]=(im,int(pk[i]),a,b,R)
W=dict(cut.W0); cut.W0.update({k:v*SC for k,v in W.items()})
s=[]
for (k,i),(im,y,a,b,R) in bank.items():
    q=segment(im,L[a:b])
    if q: s+=[dict(p=k,i=i,y=y,x0=int(x0),x1=int(x1),k=j,cost=float(q[1])) for (x0,x1),j in zip(q[0],range(a,b))]
print('first pass',len(s),len(bank),np.percentile([q['cost'] for q in s],[10,50,90]),round(time.time()-t),flush=True)
@torch.no_grad()
def recut(m):
    out=[]
    for (k,i),(im,y,a,b,R) in bank.items():
        n=R.shape[1]-60; xx=np.arange(0,n,2); w=torch.tensor(np.stack([R[3:43,x+13:x+47] for x in xx]),dtype=torch.float32)[:,None]
        lp=np.repeat(F.log_softmax(m(w),1).numpy(),2,0); xs=np.nonzero(im.sum(0))[0]
        if len(xs)<5: continue
        lo,hi=max(0,xs[0]-2),min(im.shape[1],xs[-1]+3); N=hi-lo; idx=[AI[l['c']] for l in L[a:b]]; n=len(lp)
        def score(ii,kk):
            j=np.arange(kk,N+1); x1=hi-(j-kk); x0=hi-j; c=np.clip((x0+x1)/2/SC if kk/SC<=40 else x1/SC-14,0,n-1).astype(int); return np.minimum(-lp[c,idx[ii]],6)*1.2
        q=segment(im,L[a:b],score)
        if q: out+=[dict(p=k,i=i,y=y,x0=int(x0),x1=int(x1),k=j,cost=float(q[1]),lp=float(lp[min(n-1,max(0,int(ctr(x0,x1,SC)))),AI[L[j]['c']]])) for (x0,x1),j in zip(q[0],range(a,b))]
    return out
for rd in range(3):
    ok=[q for q in s if q.get('lp',0)>-2.5 or rd==0]
    X,Y=pairs(L,bank,ok,SC); m=fitl(X,Y,5 if rd else 6); s=recut(m); lp=np.array([q['lp'] for q in s]); print('round',rd,'mean lp %.2f'%lp.mean(),'good %.2f'%(lp>-1).mean(),round(time.time()-t),flush=True)
    json.dump(s,open('vsegs.json','w'))
