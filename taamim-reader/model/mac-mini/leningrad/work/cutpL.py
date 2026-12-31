# cut matched lines into letters and save labelled Hebrew crops: crops/{p}.npz
import os,sys,pickle,time,json
PRE=os.environ.get('LPRE','preL')
os.environ['OMP_NUM_THREADS']='1'
import numpy as np,cv2,torch,torch.nn.functional as F
from multiprocessing import Pool
cv2.setNumThreads(1)
import cut; from cut import segment; import train as T; from train import crop
from refine import ctr,AI; from valign import cons
SC=float(os.environ.get('LSC','1.17')); OUT=os.environ.get('LOUT','cropsL'); cut.W0.update({k:v*SC for k,v in dict(cut.W0).items()})
NEW=['SEGOL','ZARQA','GERSHAYIM','TELISHA_GEDOLA','YETIV','PAZER']; CI={**T.CI,**{c:16+i for i,c in enumerate(NEW)}}
def lab2(l,sil):
    if l['m']: return CI.get(l['m'][0],15)
    if '\u05bd' in l['nq']: return CI['MERKHA'] if sil else -1   # a plain meteg may or may not be written: not used
    return 0
L=pickle.load(open('fullL.pkl','rb')); RG=pickle.load(open(f'rg_{PRE}.pkl','rb'))
last={}   # last word of each Hebrew verse carries silluq
for l in L:
    if l['lang']=='he': last[l['v']]=l['w']
M=None
def net():
    global M
    if M is None:
        torch.set_num_threads(1); M=T.net(27); M(torch.zeros(2,1,40,34)); M.load_state_dict(torch.load('letters448.pt')); M.eval()
    return M
@torch.no_grad()
def page(p,force=False):
    o=f'{OUT}/{p}.npz'
    if os.path.exists(o) and not force: return p,None
    m=net(); R0=pickle.load(open(f'{PRE}/{p}.pkl','rb')); X=[];meta=[]; rng=np.random.default_rng(p)
    for ci,pos,rg,rate in RG[p]:
        r,pk,P,_=R0[ci]; bn=(r>int(.45*255)).astype(np.uint8); G=cv2.resize(r,None,fx=1/SC,fy=1/SC,interpolation=cv2.INTER_AREA)
        for i,(a,b) in rg.items():
            if not any(l['lang']=='he' for l in L[a:b]): continue
            im,top=cons(bn,pk[i],P); y=pk[i]-top+3
            R=np.pad(im,((40,40),(0,0)))[y+40-int(24*SC):y+40+int(24*SC)]; R=(cv2.resize(R.astype(np.float32),None,fx=1/SC,fy=1/SC,interpolation=cv2.INTER_AREA)>.5).astype(np.uint8)[:46]
            R=np.pad(R,((0,46-R.shape[0]),(30,30))); n=R.shape[1]-60; xx=np.arange(0,n,2)
            xs=np.nonzero(im.sum(0))[0]
            if len(xs)<5: continue
            lp=np.repeat(F.log_softmax(m(torch.tensor(np.stack([R[3:43,x+13:x+47] for x in xx]),dtype=torch.float32)[:,None]),1).numpy(),2,0)
            lo,hi=max(0,xs[0]-2),min(im.shape[1],xs[-1]+3); N=hi-lo; idx=[AI[l['c']] for l in L[a:b]]; n=len(lp)
            def score(ii,kk):
                j=np.arange(kk,N+1); x1=hi-(j-kk); x0=hi-j; c=np.clip((x0+x1)/2/SC if kk/SC<=40 else x1/SC-14,0,n-1).astype(int); return np.minimum(-lp[c,idx[ii]],6)*1.2
            q=segment(im,L[a:b],score)
            if not q: continue
            v=[lp[min(n-1,max(0,int(ctr(x0,x1,SC)))),AI[L[j]['c']]] for (x0,x1),j in zip(q[0],range(a,b))]
            if np.mean(v)<=-1.2: continue
            for (x0,x1),j,s in zip(q[0],range(a,b),v):
                l=L[j]
                if l['lang']!='he': continue
                y_=lab2(l,l['w']==last[l['v']])
                if y_<0 or (y_==0 and rng.random()>.35): continue
                X.append(crop(G,dict(x0=int(x0/SC),x1=int(x1/SC),y=int((pk[i]+3)/SC)))); meta.append((j,y_,s,ci,i))
    if X: np.savez_compressed(o,X=np.stack(X),j=[q[0] for q in meta],y=np.array([q[1] for q in meta],np.int8),lp=np.array([q[2] for q in meta],np.float32),line=[q[3]*100+q[4] for q in meta])
    return p,len(X)
if __name__=='__main__':
    ps=[p for p in eval(sys.argv[1]) if p in RG]; t=time.time(); k=0
    with Pool(4) as P:
        for p,n in P.imap_unordered(page,ps): k+=n or 0
    print(len(ps),'pages',k,'crops',round(time.time()-t),'s')
