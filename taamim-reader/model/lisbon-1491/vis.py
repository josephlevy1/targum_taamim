import numpy as np,json,cv2,random
from collections import defaultdict,Counter
from train import *
import seg as S
HB0=dict(S.B); import tseg; TB=dict(S.B); S.B=HB0
def sheet(rows,fn,cols=4):
    # rows: (img, label)
    cw,ch=480,230; W=np.full((ch*((len(rows)+cols-1)//cols),cw*cols,3),255,np.uint8)
    for n,(im,t) in enumerate(rows):
        g=cv2.resize(255-im*255,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); g=g[:195,:470]
        y,x=(n//cols)*ch,(n%cols)*cw; W[y:y+g.shape[0],x:x+g.shape[1]]=g[...,None]
        cv2.putText(W,t,(x+4,y+218),0,.5,(0,0,200),1); cv2.rectangle(W,(x,y),(x+cw-1,y+ch-1),(150,150,150),1)
    cv2.imwrite(fn,W)
L=load(); res=json.load(open('segs2.json')); P=np.zeros((len(res),len(CL)))
for f in range(5): z=np.load(f'f{f}.npz'); P[z['i']]=z['p']
Y=np.array([lab(L[q['k']]) for q in res]);A=P.argmax(1)
C=Counter((CL[a],CL[b]) for a,b in zip(Y,A) if a!=b); print(C.most_common(22))
hB=dict(S.B); ls={}
W=defaultdict(list)
for i,q in enumerate(res): W[(q['p'],L[q['k']]['w'])].append(i)
sk={0,CI['OTHER']}; bad=[]
for w,ii in W.items():
    t={Y[i] for i in ii}-sk;a={A[i] for i in ii}-sk
    if t!=a and P[ii].max(1).min()>.6: bad.append((w,ii,t,a))
print('confident disagreements',len(bad)); random.seed(1); random.shuffle(bad)
rows=[]
for w,ii,t,a in bad[:20]:
    p=w[0]; ls.setdefault(p,S.lines(p)); r=ls[p][0]; q=[res[i] for i in ii]; y=q[0]['y']; x0=min(x['x0'] for x in q);x1=max(x['x1'] for x in q)
    rows.append((r[max(0,y-30):y+36,max(0,x0-14):x1+14],f"{w[0]} exp {'+'.join(CL[c] for c in t) or '-'} | got {'+'.join(CL[c] for c in a) or '-'}"))
sheet(rows,'bad.png')
S.B=TB; LA=load('ar'); tr=json.load(open('tsegs2.json')); TP=np.load('tp.npy'); tl={}
rows=[]; d=json.load(open('tdis.json')); random.shuffle(d)
for w,ii,t,a in d[:20]:
    p=w[0]; tl.setdefault(p,S.lines(p)); r=tl[p][0]; q=[tr[i] for i in ii]; y=q[0]['y'];x0=min(x['x0'] for x in q);x1=max(x['x1'] for x in q)
    rows.append((r[max(0,y-24):y+30,max(0,x0-14):x1+14],f"{w[0]} exp {'+'.join(t)} | got {'+'.join(a) or '-'} {len(q)}"))
sheet(rows,'tbad.png')
