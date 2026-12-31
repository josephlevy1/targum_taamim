import pickle,numpy as np
from collections import defaultdict,Counter
from cutp import L
import train as T, cutp
CL2=T.CL+cutp.NEW; D=pickle.load(open('read.pkl','rb')); vend={}
W=defaultdict(list)
for i,l in enumerate(L): W[l['w']].append(i)
EQ=str.maketrans('שצזסטק','תעדתתכ')
def key(ii): return ''.join(L[i]['b'] for i in ii).translate(EQ)
def lcs(a,b):
    d=np.zeros((len(a)+1,len(b)+1),int)
    for i in range(len(a)):
        for j in range(len(b)): d[i+1,j+1]=d[i,j]+1 if a[i]==b[j] else max(d[i,j+1],d[i+1,j])
    i,j=len(a),len(b); m=[]
    while i and j:
        if a[i-1]==b[j-1] and d[i,j]==d[i-1,j-1]+1: m.append((i-1,j-1)); i-=1;j-=1
        elif d[i-1,j]>=d[i,j-1]: i-=1
        else: j-=1
    return m[::-1]
R={}
for p,ms in D.items():
    q=defaultdict(list)
    for t in ms: q[(L[t[0]]['w'],t[2],t[3])].append(t)
    for (w,ci,y),ts in q.items():
        if len(ts)!=len(W[w]) or min(t[1] for t in ts)<-1.6: continue
        mk=[(k,CL2[t[6]],t[7]) for k,t in enumerate(sorted(ts)) if t[6]]; R[w]=dict(p=p,ci=ci,y=y,x0=min(t[4] for t in ts),x1=max(t[5] for t in ts),mk=mk,conf=min(t[7] for t in ts))
V=defaultdict(lambda:dict(he=[],ar=[]))
for w,ii in W.items():
    l=L[ii[0]]; V[l['v']][l['lang']].append(w)
diff=[];shift=[];ag=Counter()
PO={'PASHTA','TELISHA_QETANA','TELISHA_GEDOLA','SEGOL','ZARQA','YETIV','QADMA'}
for v,z in V.items():
    h,a=sorted(z['he']),sorted(z['ar'])
    if not any(w in R for w in h) or not a: continue
    S=np.zeros((len(h),len(a)))
    for i,x in enumerate(h):
        for j,y in enumerate(a):
            kx,ky=key(W[x]),key(W[y]); n=len(lcs(kx,ky)); S[i,j]=max(0,2*n/(len(kx)+len(ky))-.45 if n>=2 else 0)
    d=np.zeros((len(h)+1,len(a)+1))
    for i in range(len(h)):
        for j in range(len(a)): d[i+1,j+1]=max(d[i,j]+S[i,j],d[i,j+1],d[i+1,j])
    i,j=len(h),len(a)
    while i and j:
        if S[i-1,j-1]>0 and abs(d[i,j]-d[i-1,j-1]-S[i-1,j-1])<1e-9:
            x,y,s=h[i-1],a[j-1],S[i-1,j-1]; i-=1;j-=1
            if x not in R or y not in R or R[x]['p']!=R[y]['p'] or s<.2: continue
            X,Y=R[x],R[y]
            if len(X['mk'])!=1 or len(Y['mk'])!=1 or min(X['conf'],Y['conf'])<.8: ag['skip']+=1; continue
            tx=[m for k in W[x] for m in L[k]['m']]
            if tx!=[X['mk'][0][1]]: continue    # ink must agree with the printed Hebrew
            kh,mh=X['mk'][0][:2]; ka,ma=Y['mk'][0][:2]; al=dict(lcs(key(W[x]),key(W[y])))
            ag['same' if mh==ma else 'diff']+=1
            sh=''.join(L[k]['c'] for k in W[x]); sa=''.join(L[k]['c'] for k in W[y]); rec=(v,x,y,sh,sa,mh,ma,kh,ka,round(s,2),round(min(X['conf'],Y['conf']),2),X['p'])
            if mh!=ma: diff.append(rec)
            else:
                ag['same place' if al.get(kh)==ka else 'other place']+=1
                if mh not in PO and kh in al and al[kh]!=ka: shift.append(rec)
        elif d[i-1,j]>=d[i,j-1]: i-=1
        else: j-=1
print(ag); pickle.dump((diff,shift,R),open('pick.pkl','wb'))
if __name__=='__main__':
    for n,q in(('DIFF',diff),('SHIFT',shift)):
        print(n,len(q),Counter((r[5],r[6]) for r in q).most_common(12))
        for r in sorted(q,key=lambda r:-r[10])[:45]: print(*r)
