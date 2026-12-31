import numpy as np, json, cv2
from seg import *; from ocr import cons; from align import *
W0=dict(zip('אבגדהוזחטיכלמנסעפצקרשתךםןףץ',[24,21,15,20,22,9,11,22,21,8,19,18,22,13,22,20,20,20,21,19,25,24,19,23,9,20,18]))
def segment(img,letters,score=None):
    """right-to-left cuts. img consonant-only; returns list of (x0,x1) or None"""
    col=img.sum(0).astype(float); xs=np.nonzero(col)[0]
    if len(xs)<5: return None
    lo,hi=max(0,xs[0]-2),min(img.shape[1],xs[-1]+3); N=hi-lo; n=len(letters)
    c=col[lo:hi][::-1]  # RTL
    cs=np.concatenate([[0],np.cumsum(c)])
    tot=sum(W0[l['c']] for l in letters); sc=np.clip((c>0).sum()/tot,.7,1.3)
    INF=1e9; D=np.full((n+1,N+1),INF); K=np.zeros((n+1,N+1),int); D[0,:6]=0
    cutc=np.minimum(np.concatenate([c,[0]]),np.concatenate([[0],c]))*.6
    for i,l in enumerate(letters):
        w=W0[l['c']]*sc; newword = i+1<n and letters[i+1]['w']!=l['w']
        ks=np.arange(max(4,int(w*.45)),int(w*2.2)+(70 if l['c'] in 'אהדרתםלח' else 25))
        best=np.full(N+1,INF); arg=np.zeros(N+1,int)
        for k in ks:
            if k>N: break
            ink=cs[k:]-cs[:-k]
            zero=np.maximum(0,k-w*1.25)
            cost=np.where(k<w,((k-w)/(w*.22))**2,np.minimum(((k-w)/(w*.3))**2,3+zero*.12))
            cc=D[i,:N+1-k]+cost+np.where(ink<w*2.2,6,0)
            if score is not None: cc=cc+score(i,k)
            tgt=best[k:]; m=cc<tgt; tgt[m]=cc[m]; arg[k:][m]=k
        D[i+1]=best+cutc; K[i+1]=arg
    e=N-np.arange(N+1); fin=D[n]+np.where(e<8,0,e*.5)
    j=int(fin.argmin())
    if fin[j]>=INF/2: return None
    out=[]; tot=fin[j]
    for i in range(n,0,-1):
        k=K[i,j]; out.append((hi-j,hi-(j-k))); j-=k
    return out[::-1],tot/n
def allsegs():
    L=load(); rg=lineranges(json.load(open('ocr.json')),L); ls={}; used=set(); res=[]
    for (p,i),(s,e) in rg.items():
        if p not in ls: ls[p]=lines(p)
        r,pk,P,_=ls[p]; im,top=cons(r,pk[i],P); q=segment(im,L[s:e])
        if q is None: print('fail',p,i); continue
        for (a,b),k in zip(q[0],range(s,e)): res.append(dict(p=p,i=i,y=int(pk[i]),x0=int(a),x1=int(b),k=k,cost=float(q[1])))
    return L,ls,res
if __name__=='__main__':
    L,ls,res=allsegs(); json.dump(res,open('segs.json','w')); print(len(res))
    import collections
    c=collections.OrderedDict(((q['p'],q['i']),q['cost']) for q in res); print(sorted(round(v,1) for v in c.values()))
    v={}
    for p in (12,17):
        r=ls[p][0]; im=cv2.cvtColor(255-r*255,cv2.COLOR_GRAY2BGR); im=cv2.resize(im,None,fx=2,fy=2)
        for q in res:
            if q['p']==p:
                for x in (q['x0'],): cv2.line(im,(2*x,2*q['y']-34),(2*x,2*q['y']+34),(0,0,255),1)
                if L[q['k']]['w']!=L[q['k']-1]['w']: cv2.line(im,(2*q['x1'],2*q['y']-34),(2*q['x1'],2*q['y']+34),(0,160,0),3)
        v[p]=im[:1000]
    cv2.imwrite('cut.png',np.hstack([v[12],v[17][:, :]]))
