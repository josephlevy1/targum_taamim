# The hint: a separate step after the picture model. It never changes the model.
# score(mark m on letter k) = A*log[q(m)/q(none)]  +  S*( log P(m,k | matched Hebrew word, Aramaic stress) - what the model already assumes )
import pickle,numpy as np,glob
from collections import defaultdict
from hstat import L,W,CTX,CL2,CIX,syl,pos,cons
NC=len(CL2); QP=(CIX['PASHTA'],CIX['QADMA'])
def base():
    n=np.zeros(NC)
    for f in glob.glob('crops/*.npz')+glob.glob('crops19/*.npz'): n+=np.bincount(np.load(f)['y'],minlength=NC)
    n=n+1; return np.log(n/n.sum())
PI=base()
WB=np.exp(PI); WB[0]=0; WB=.75*WB/WB.sum(); WB[0]=.25     # marks per word when nothing is known
SM=.05/NC                                                          # floor the training put under every class (label smoothing)
def end(w):
    ii=W[w]; s=syl(w); lv=''.join(sorted(set(L[ii[s[-1]]]['nq']))) if s else ''
    return ('1' if len(s)<2 else '2',len(ii)-1-(s[-1] if s else 0),L[ii[-1]]['b'],lv)
def mix(c,b,k): return (c+k*b)/(c.sum()+k)
class Hint:
    """Learns, from pages outside the review words, P(mark | Hebrew mark, which of the matched words this is, the word) and P(letter | stress)."""
    def __init__(s): s.m=defaultdict(lambda:np.zeros(NC)); s.k=defaultdict(lambda:np.zeros(4)); s.kk=defaultdict(lambda:np.zeros(4)); s.on=False
    PC={'ult':0,'pen':1,'last':2,'other':3}
    def pm(s,w):
        h,sl,_,_=CTX[w]; id_=np.zeros(NC); a=CIX['MERKHA'] if h=='SILLUQ' else CIX.get(h,0) if h not in('NONE','NOHEB') else 0; id_[a]=.9; id_=id_+.1*WB
        p=mix(s.m[sl],id_,20) if sl[:2]!='11' else id_
        p=mix(s.m[h,sl],p,8); return mix(s.m[h,sl,cons(w)],p,6)
    def pk(s,w,m):
        c=np.array([s.PC[x] for x in pos(w)]); g='post' if CL2[m] in('PASHTA','TELISHA_QETANA','SEGOL','ZARQA') else 'pre' if CL2[m] in('TELISHA_GEDOLA','YETIV') else 'str'
        p=mix(s.k[g],np.array([.7,.1,.15,.05]),5); 
        if g=='str': p=mix(s.kk[end(w)],p,6)
        n=np.bincount(c,minlength=4); p=np.where(n>0,p,0); p=p/p.sum(); return p[c]/n[c]
    def prior(s,w):
        """log P(none), log P(m on k)"""
        pm=s.pm(w); K=len(W[w]); P=np.zeros((K,NC))
        cache={}
        for m in range(1,NC):
            g=CL2[m] if CL2[m] in('PASHTA','TELISHA_QETANA','SEGOL','ZARQA','TELISHA_GEDOLA','YETIV') else 'str'
            if g not in cache: cache[g]=s.pk(w,m)
            P[:,m]=pm[m]*cache[g]
        return np.log(pm[0]+1e-6),np.log(P+1e-7)
    def score(s,w,P,A=1.,S=1.):
        q=np.log(np.maximum(P-SM,0)+1e-4); z=A*(q-q[:,:1]); z[:,0]=-np.inf
        if S: n,pr=s.prior(w); z=z+S*(pr-(PI-PI[0])[None]-n); z[:,0]=-np.inf
        return z            # no mark = 0
    def fit(s,R,it=4,A=1.):
        for n in range(it):
            M=defaultdict(lambda:np.zeros(NC));K=defaultdict(lambda:np.zeros(4));KK=defaultdict(lambda:np.zeros(4))
            for w,r in R.items():
                z=s.score(w,r['P'],A); t=np.exp(np.minimum(z,50)); Z=1+t.sum(); t=t/Z; pm=t.sum(0); pm[0]=1/Z; h,sl,_,_=CTX[w]
                for key in(sl,(h,sl),(h,sl,cons(w))): M[key]+=pm
                for k,c in enumerate(pos(w)):
                    for g,ms in(('post',[CIX[x] for x in('PASHTA','TELISHA_QETANA','SEGOL','ZARQA')]),('pre',[CIX[x] for x in('TELISHA_GEDOLA','YETIV')])): K[g][s.PC[c]]+=t[k,ms].sum(); 
                    o=t[k].sum()-t[k,[CIX[x] for x in('PASHTA','TELISHA_QETANA','SEGOL','ZARQA','TELISHA_GEDOLA','YETIV')]].sum(); K['str'][s.PC[c]]+=o; KK[end(w)][s.PC[c]]+=o
            s.m,s.k,s.kk=M,K,KK
        return s
def ink(P):
    """the model alone: marks as [(letter,mark)], and how sure it is of its least sure letter"""
    a=P.argmax(1); return [(int(k),int(m)) for k,m in enumerate(a) if m],float(P.max(1).min())
def read(H,w,P,A=1.,S=.5,clear=.8):
    """(picture reading, reading with the hint, sureness of the picture, flag). A clear picture is never overruled."""
    i,c=ink(P)
    if len(i)>1: return i,i,c,'picture shows two marks'
    z=H.score(w,P,A,S); k,m=np.unravel_index(z.argmax(),z.shape); h=[(int(k),int(m))] if z[k,m]>0 else []
    g=lambda m:QP[0] if m==QP[1] else m
    if h!=i and c<clear: return i,h,c,'changed by the hint'
    pm=H.pm(w).copy(); pm[QP[0]]+=pm[QP[1]]; pm[QP[1]]=0; e=int(pm.argmax()); r=g(i[0][1]) if i else 0
    if r!=e and pm[r]<.1: return i,i,c,('clear picture, differs from the Hebrew' if c>=clear else 'unclear, and fits no likely mark')
    return i,i,c,''
