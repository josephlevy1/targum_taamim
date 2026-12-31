# letter-shape model trained on first-pass cuts, then re-cut; writes segs2.json (and tsegs2.json for the Targum column)
import torch,numpy as np,json,sys,cv2,torch.nn.functional as F,time
import seg,cut,train as T
from align import *; from ocr import cons
torch.set_num_threads(4); torch.set_flush_denormal(True)
AL='אבגדהוזחטיכלמנסעפצקרשתךםןףץ'; AI={c:i for i,c in enumerate(AL)}
HB=dict(seg.B)
def linebank(L,ocr,scale):
    rg={k:v for k,v in lineranges(ocr,L).items() if v[1]-v[0]>=3}; ls={}; bank={}
    for (p,i),(a,b) in rg.items():
        if p not in ls: ls[p]=seg.lines(p)
        r,pk,P,_=ls[p]; im,top=cons(r,pk[i],P); y=pk[i]-top
        R=np.pad(im,((40,40),(0,0)))[y+40-int(24*scale):y+40+int(24*scale)]
        if scale!=1: R=(cv2.resize(R.astype(np.float32),None,fx=1/scale,fy=1/scale)>.5).astype(np.uint8)
        R=np.pad(R[:46],((0,max(0,46-R[:46].shape[0])),(30,30))); bank[(p,i)]=(im,int(pk[i]),a,b,R)
    return bank
def ctr(x0,x1,s): return (x0+x1)/2/s if (x1-x0)/s<=40 else (x1/s-14)
def pairs(L,bank,segs,scale):
    X=[];Y=[]
    for q in segs:
        b=bank.get((q['p'],q['i']))
        if b is None: continue
        c=int(ctr(q['x0'],q['x1'],scale))+30
        w=b[4][:,max(0,c-20):c+20]
        if w.shape!=(46,40): continue
        X.append(w); Y.append(AI[L[q['k']]['c']])
    return torch.tensor(np.stack(X),dtype=torch.float32)[:,None],torch.tensor(Y)
def fitl(X,Y,ep=8):
    m=T.net(27); m(X[:2,:,3:-3,3:-3]); o=torch.optim.AdamW(m.parameters(),3e-3,weight_decay=1e-2)
    for e in range(ep):
        m.train()
        for j in torch.randperm(len(X)).split(96):
            dx,dy=np.random.randint(1,6),np.random.randint(1,6); l=F.cross_entropy(m(X[j][:,:,dy:dy+40,dx:dx+34]),Y[j],label_smoothing=.1); o.zero_grad();l.backward();o.step()
    return m.eval()
@torch.no_grad()
def recut(L,bank,m,scale):
    W=dict(cut.W0); cut.W0.update({k:v*scale for k,v in W.items()}); out=[]
    for (p,i),(im,y,a,b,R) in bank.items():
        n=R.shape[1]-60; w=torch.tensor(np.stack([R[3:43,x+30-17:x+30+17] for x in range(n)]),dtype=torch.float32)[:,None]
        lp=F.log_softmax(m(w),1).numpy(); xs=np.nonzero(im.sum(0))[0]
        if len(xs)<5: continue
        lo,hi=max(0,xs[0]-2),min(im.shape[1],xs[-1]+3); N=hi-lo; idx=[AI[l['c']] for l in L[a:b]]
        def score(ii,k):
            j=np.arange(k,N+1); x1=hi-(j-k); x0=hi-j
            c=np.clip((x0+x1)/2/scale if k/scale<=40 else x1/scale-14,0,n-1).astype(int)
            return np.minimum(-lp[c,idx[ii]],6)*1.2
        q=cut.segment(im,L[a:b],score)
        if q is None: continue
        for (x0,x1),k in zip(q[0],range(a,b)): out.append(dict(p=p,i=i,y=y,x0=int(x0),x1=int(x1),k=k,cost=float(q[1]),lp=float(lp[min(n-1,max(0,int(ctr(x0,x1,scale)))),AI[L[k]['c']]])))
    cut.W0.update(W); return out
if __name__=='__main__':
    torch.manual_seed(0); t=time.time()
    L=load(); bank=linebank(L,json.load(open('ocr.json')),1); s=json.load(open('segs.json'))
    for r in range(2):
        X,Y=pairs(L,bank,s,1); m=fitl(X,Y); s2=recut(L,bank,m,1); print('heb round',r,'mean letter lp',np.mean([q['lp'] for q in s2]),'moved',np.mean([abs(a['x0']-b['x0'])>6 for a,b in zip(s,s2)]) if len(s)==len(s2) else 'n/a',round(time.time()-t)); s=s2
    json.dump(s,open('segs2.json','w')); torch.save(m.state_dict(),'letters.pt')
    import tseg
    LA=load('ar'); tb=linebank(LA,[tuple(x) for x in json.load(open('tocr.json'))],40/51)
    s=recut(LA,tb,m,40/51); print('targ',np.mean([q['lp'] for q in s]))
    X,Y=pairs(LA,tb,s,40/51); m2=fitl(X,Y); s=recut(LA,tb,m2,40/51); print('targ2',np.mean([q['lp'] for q in s]),len(s),round(time.time()-t))
    json.dump(s,open('tsegs2.json','w'))
