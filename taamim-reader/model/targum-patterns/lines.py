# colour crops of the manuscript lines that hold given Targum words (no model involved)
import cv2,numpy as np,pickle,functools
import vseg; from q1 import *
F=.75; RG=pickle.load(open('rg.pkl','rb')); T0=set(range(60,76))
LOC={}
for p,cs in RG.items():
    if p in T0: continue
    for ci,pos,rg,rate in cs:
        for i,(a,b) in rg.items():
            for k in range(a,b): LOC[L[k]['w']]=(p,ci,i)
@functools.lru_cache(4)
def pg(p): return cv2.imread(f'/tmp/taam/vat/pg/{p}.jpg'),vseg.cols(p)
def col(p,ci,y0_,y1_,Z=1.6):
    g,cs=pg(p); r,b,pk,P,a,c=cs[ci]; h=cv2.resize(g,None,fx=F,fy=F).shape[0]; y0=int(h*.10); m=int(int(440*F)/2+26); xs=max(0,c-m); w2=r.shape[1]
    real=min(c+m,int(g.shape[1]*F))-xs; A=np.vstack([cv2.getRotationMatrix2D((w2/2,r.shape[0]/2),a,1),[0,0,1]])
    X=np.array([[Z,0,0],[0,Z,-y0_*Z],[0,0,1.]])@A@np.array([[F,0,-xs+w2-real],[0,F,-y0],[0,0,1.]])
    return cv2.warpAffine(g,X[:2],(int(w2*Z),int((y1_-y0_)*Z)),flags=cv2.INTER_CUBIC,borderValue=(255,255,255))
def item(ws,label):
    ls=[LOC.get(w) for w in ws]; ls=[x for x in ls if x]
    if not ls: return None
    p,ci,i=ls[0]; js=sorted({x[2] for x in ls if x[:2]==(p,ci)}); pk=pg(p)[1][ci][2]
    im=col(p,ci,pk[js[0]]-34,pk[js[-1]]+46); im=cv2.copyMakeBorder(im,24,6,2,6,cv2.BORDER_CONSTANT,value=(225,225,225)); cv2.putText(im,label+f' p{p}',(4,17),0,.5,(0,0,200),1); return im
def grid(T,f,per=3):
    T=[t for t in T if t is not None]; cols=[[] for _ in range(per)]; hs=[0]*per
    for t in T: k=int(np.argmin(hs)); cols[k].append(t); hs[k]+=t.shape[0]
    H=max(hs); cv2.imwrite(f,np.hstack([np.vstack(c+[np.full((H-h,T[0].shape[1],3),255,np.uint8)]) if h<H else np.vstack(c) for c,h in zip(cols,hs)])); return len(T)
if __name__=='__main__':
    Q=[(v,ws,i) for v,ws,i in phrases([{'מן'},{'קדם'},YY]) if all(LOC.get(w,(0,))[0] not in T0 for w in ws[i:i+3])]
    n=0;T=[]
    pickle.dump(Q,open('mq.pkl','wb')); print(len(Q))
    for k,(v,ws,i) in enumerate(Q): T.append(item(ws[max(0,i-1):i+3],f'{k} {v}'))
    print([k for k,t in enumerate(T) if t is None])
    for s in range(0,len(T),16): grid(T[s:s+16],f'mq{s//16}.png',4)
