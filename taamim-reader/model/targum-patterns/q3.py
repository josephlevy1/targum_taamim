from q2 import *
import numpy as np
from pick import key,lcs
def anchors(h,a):
    S=np.zeros((len(h),len(a)))
    for i,x in enumerate(h):
        for j,y in enumerate(a):
            kx,ky=key(W[x]),key(W[y]); n=len(lcs(kx,ky)); S[i,j]=max(0,2*n/(len(kx)+len(ky))-.45 if n>=2 else 0)
            if cons(x)=='יהוה' and cons(y)=='יי': S[i,j]=.6
            if cons(x)=='את' and cons(y)=='ית': S[i,j]=.4
    d=np.zeros((len(h)+1,len(a)+1))
    for i in range(len(h)):
        for j in range(len(a)): d[i+1,j+1]=max(d[i,j]+S[i,j],d[i,j+1],d[i+1,j])
    i,j=len(h),len(a); o=[]
    while i and j:
        if S[i-1,j-1]>0 and abs(d[i,j]-d[i-1,j-1]-S[i-1,j-1])<1e-9: o.append((i-1,j-1)); i-=1;j-=1
        elif d[i-1,j]>=d[i,j-1]: i-=1
        else: j-=1
    return o[::-1]
G=[]
for v in VH:
    h,a=VH[v],VA[v]
    if not a or not any(w in R for w in a): continue
    o=[(-1,-1)]+anchors(h,a)+[(len(h),len(a))]
    for (i,j),(i2,j2) in zip(o,o[1:]):
        if i2-i==2 and j2-j==3:
            y=a[j+1:j2]
            if all(w in R for w in y): G.append((v,cons(h[i+1]),hm(h[i+1]),' '.join(cons(w) for w in y),mk(y[0]),mk(y[1]),min(R[w]['conf'] for w in y),y))
if __name__=='__main__':
    print(len(G)); 
    G=[g for g in G if g[6]>.6 and g[2]!='-']; print(len(G)); c=Counter(g[3] for g in G); print(c.most_common(12)); print('first word unmarked',sum(g[4]=='-' for g in G),'second has the Hebrew mark',sum(g[5]==g[2] for g in G),'first has it',sum(g[4]==g[2] for g in G))
    print(Counter((g[2],g[4],g[5]) for g in G).most_common(40))
    for g in G[:70]: print(*g[:6])
