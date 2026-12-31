# locate each column in the whole Torah + Targum text and give each line a letter range -> rg.pkl
import pickle,sys,os,re,numpy as np,json,io,contextlib
PRE=os.environ.get('LPRE','preL')
from collections import defaultdict,Counter
from multiprocessing import Pool
import align; from align import norm
L=pickle.load(open('fullL.pkl','rb')); TX=''.join(l['b'] for l in L); K=4
IX=defaultdict(list)
for i in range(len(TX)-K+1): IX[TX[i:i+K]].append(i)
def loc(a):
    v=Counter()
    for i in range(len(a)-K+1):
        q=IX.get(a[i:i+K],[])
        if len(q)<150:
            for j in q: v[(j-i)//400]+=1/len(q)
    if not v: return None,0
    s={k:v[k-1]+v[k]+v[k+1] for k in v}; k=max(s,key=s.get); o=[x for kk,x in s.items() if abs(kk-k)>4]
    return k*400,s[k]/max(1e-6,max(o or [0]))
def one(p):
    if not os.path.exists(f'{PRE}/{p}.pkl'): return p,None
    R=pickle.load(open(f'{PRE}/{p}.pkl','rb')); out=[]
    a=[''.join(norm(t) for t in c[3]) for c in R]; g=[loc(x) if len(x)>60 else (None,0) for x in a]
    for ci,c in enumerate(R):
        pos,rt=g[ci]
        if pos is None or rt<1.5:   # use a trusted neighbour column
            n=[(g[j][0]+(ci-j)*650) for j in range(3) if g[j][0] is not None and g[j][1]>=2]
            if not n or len(a[ci])<60: out.append((ci,None,{},0)); continue
            pos=n[0]
        s=max(0,pos-1500); W=L[s:pos+3000]
        with contextlib.redirect_stdout(io.StringIO()) as f: 
            try: r=align.lineranges([(0,i,t) for i,t in enumerate(c[3])],W)
            except Exception as e: r={}
        m=re.search(r'match ([\d.]+)',f.getvalue())
        out.append((ci,pos,{k[1]:(x+s,y+s) for k,(x,y) in r.items() if 5<=y-x<=34},float(m[1]) if m else 0))
    return p,out
if __name__=='__main__':
    ps=eval(sys.argv[1]); A={}
    with Pool(4) as P:
        for p,o in P.imap(one,ps):
            if o is None: continue
            A[p]=o
    pickle.dump(A,open(f'rg_{PRE}.pkl','wb')); n=sum(len(c[2]) for o in A.values() for c in o); print('pages',len(A),'lines',n,'of',81*len(A))
    for p in sorted(A)[::max(1,len(A)//40)]: print(p,[(L[min(x for x,_ in c[2].values())]['v'] if c[2] else None,len(c[2]),c[3]) for c in A[p]])
