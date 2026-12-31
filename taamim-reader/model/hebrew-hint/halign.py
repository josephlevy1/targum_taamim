# Match each Hebrew word to its Targum word(s) by meaning and order: a word-for-word lexicon learnt from the whole Torah + spelling + order.
import pickle,numpy as np
from collections import defaultdict
L=pickle.load(open('full.pkl','rb')); W=defaultdict(list)
for i,l in enumerate(L): W[l['w']].append(i)
EQ=str.maketrans('שצזסטק','תעדתתכ')
cons=lambda w:''.join(L[i]['b'] for i in W[w])
VH=defaultdict(list);VA=defaultdict(list)
for w in sorted(W): (VH if L[W[w][0]]['lang']=='he' else VA)[L[W[w][0]]['v']].append(w)
def lcsr(a,b):
    d=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i,x in enumerate(a):
        for j,y in enumerate(b): d[i+1][j+1]=d[i][j]+1 if x==y else max(d[i][j+1],d[i+1][j])
    return 2*d[-1][-1]/(len(a)+len(b))
def lexicon(it=6):
    T=defaultdict(lambda:1.); 
    for n in range(it):
        c=defaultdict(float);s=defaultdict(float)
        for v in VH:
            h=[cons(w) for w in VH[v]]; a=[cons(w) for w in VA[v]]; H=len(h);A=len(a)
            for j,y in enumerate(a):
                p=[T[x,y]*np.exp(-8*abs((i+.5)/H-(j+.5)/A)) for i,x in enumerate(h)]; z=sum(p)
                for x,q in zip(h,p): c[x,y]+=q/z; s[x]+=q/z
        T=defaultdict(lambda:1e-6,{k:v/s[k[0]] for k,v in c.items() if v/s[k[0]]>1e-5})
    return dict(T)
sim=lambda x,y:lcsr(x.translate(EQ),y.translate(EQ))
def align(v,T):
    """list of ([hebrew words],[targum words]); steps 1-1,1-2,1-3,2-1,1-0,0-1"""
    h,a=VH[v],VA[v]; ch=[cons(w) for w in h];ca=[cons(w) for w in a]
    S=np.array([[np.log(T.get((x,y),0)+.012*max(0,sim(x,y)-.3)**2*20+1e-4) for y in ca] for x in ch])
    n,m=len(h),len(a); D=np.full((n+1,m+1),-1e9); D[0,0]=0; B={}
    SK=np.log(1e-4)-.5
    for i in range(n+1):
        for j in range(m+1):
            if i==j==0: continue
            o=[]
            if i and j: o.append((D[i-1,j-1]+S[i-1,j-1],1,1))
            if i and j>1: o.append((D[i-1,j-2]+S[i-1,j-2:j].sum()-1.0,1,2))
            if i and j>2: o.append((D[i-1,j-3]+S[i-1,j-3:j].sum()-2.0,1,3))
            if i>1 and j: o.append((D[i-2,j-1]+S[i-2:i,j-1].max()-3.0,2,1))
            if i: o.append((D[i-1,j]+SK*.7,1,0))
            if j: o.append((D[i,j-1]+SK,0,1))
            s,di,dj=max(o); D[i,j]=s; B[i,j]=(di,dj)
    i,j,out=n,m,[]
    while i or j:
        di,dj=B[i,j]; out.append((h[i-di:i],a[j-dj:j],float(S[i-di:i,j-dj:j].max()) if di and dj else -9)); i-=di;j-=dj
    return out[::-1]
if __name__=='__main__':
    from collections import Counter
    T=lexicon(); AL={v:align(v,T) for v in VH if VA[v]}; pickle.dump((T,AL),open('halign.pkl','wb'))
    print(Counter((len(x),len(y)) for q in AL.values() for x,y,_ in q))
    import random; random.seed(3)
    for v in ['Genesis:22:7']+random.sample(sorted(AL),7): print(v,' | '.join(' '.join(cons(w) for w in x)+' = '+' '.join(cons(w) for w in y) for x,y,_ in AL[v]))
