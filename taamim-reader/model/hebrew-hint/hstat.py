import pickle,numpy as np
from collections import Counter,defaultdict
from halign import L,W,VH,VA,cons
import train as T, cutp
CL2=T.CL+cutp.NEW; CIX={c:i for i,c in enumerate(CL2)}; CIX['METEG']=2
_,AL=pickle.load(open('halign.pkl','rb'))
FULL=set('ִֵֶַָׇֹֺֻ')
def hmark(w):
    ii=W[w]; m=[x for i in ii for x in L[i]['m'] if x!='SOF_PASUK']
    if w==VH[L[ii[0]]['v']][-1]: return 'SILLUQ'
    if m: return m[-1] if m[-1] in CIX else 'OTHER'
    return 'NONE'
CTX={}
for v,q in AL.items():
    for h,a,s in q:
        for n,w in enumerate(a):
            m=[hmark(x) for x in h]; m=[x for x in m if x!='NONE'] or ['NONE']
            CTX[w]=(m[-1] if h else 'NOHEB',f'{len(h)}{len(a)}{"abc"[n]}',tuple(h),s)
def syl(w):
    """letter index of each syllable's onset, from the printed vowels"""
    ii=W[w]; o=[]
    for k,i in enumerate(ii):
        c=L[i]['c'];q=set(L[i]['nq'])
        if c=='ו' and k and ('ֹ' in q or ('ּ' in q and not q&FULL)): 
            if not o or o[-1]!=k-1: o.append(k-1)
        elif q&FULL: o.append(k)
    return o
def words(D):
    R={}
    for p,ms in D.items():
        q=defaultdict(list)
        for t in ms: q[(L[t[0]]['w'],t[2],t[3])].append(t)
        for (w,ci,y),ts in q.items():
            if len(ts)!=len(W[w]) or min(t[1] for t in ts)<-1.6: continue
            ts.sort(key=lambda t:t[0]); R[w]=dict(p=p,ci=ci,y=y,x0=min(t[4] for t in ts),x1=max(t[5] for t in ts),P=np.stack([t[6] for t in ts]).astype(np.float64))
    return R
def pos(w):
    """class of each letter: last-syllable onset, one before, last letter, other"""
    n=len(W[w]); s=syl(w); c=['other']*n
    c[-1]='last'
    if len(s)>1: c[s[-2]]='pen'
    if s: c[s[-1]]='ult'
    return c
if __name__=='__main__':
    R=words(pickle.load(open('read_mw.pkl','rb'))); A={w:r for w,r in R.items() if L[W[w][0]]['lang']=='ar'}; print('targum words read',len(A),'with match',sum(w in CTX for w in A))
    t=defaultdict(Counter);pp=defaultdict(Counter); n=0
    for w,r in A.items():
        P=r['P'];a=P.argmax(1);c=P.max(1).min(); mk=[(k,CL2[x]) for k,x in enumerate(a) if x]
        if c<.85 or len(mk)>1: continue
        h,s,_,_=CTX[w]; m=mk[0][1] if mk else 'NONE'; t[s][(h,m)]+=1; n+=1
        if mk: pp[m][pos(w)[mk[0][0]]]+=1
    print('clear',n)
    for s in('11a','12a','12b','13a','13b','13c','21a'):
        N=sum(t[s].values()); ok=sum(v for (h,m),v in t[s].items() if h==m or (h=='SILLUQ' and m=='MERKHA')); print(s,N,'same mark',round(ok/max(1,N),3),[x for x in t[s].most_common(60) if x[0][0]!=x[0][1] and x[0]!=('SILLUQ','MERKHA')][:12])
    for m,x in pp.items(): z=sum(x.values()); print(m,z,{k:round(v/z,2) for k,v in x.items()})
