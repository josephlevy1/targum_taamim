from q1 import *
import unicodedata
hm=lambda w:'+'.join(m for k in W[w] for m in L[k]['m']) or '-'
# pair the n-th Hebrew ויאמר of a verse with the n-th Targum ואמר, only when both counts are equal
from ctx import ty
rows=[]
for v in VH:
    h=[w for w in VH[v] if cons(w)=='ויאמר']; a=[w for w in VA[v] if cons(w)=='ואמר']
    if len(h)!=len(a): continue
    for x,y in zip(h,a):
        if y not in R: continue
        ra=R[y]; rh=mk(x); j=VA[v].index(y); nx=VA[v][j+1] if j+1<len(VA[v]) else None; i=VH[v].index(x)
        rows.append((v,hm(x),rh,mk(y),ra['conf'],cons(nx) if nx else '',ty(nx) if nx else '',mk(nx) if nx else None,cons(VH[v][i+1]) if i+1<len(VH[v]) else '',ra['p'],y,ra['mk'][0][0] if ra['mk'] else None))
if __name__=='__main__':
    print(len(rows))
    for c in (0,.8):
        t=defaultdict(Counter)
        for r in rows:
            if r[4]>=c: t[r[1]][r[3]]+=1
        print('conf',c)
        for h,x in sorted(t.items(),key=lambda z:-sum(z[1].values())): print(' ',h,sum(x.values()),dict(x.most_common(6)))
    print('letter of the mark in ואמר',Counter(r[11] for r in rows if r[4]>=.8))
    for H in('MAHAPAKH','DARGA'):
        print(H); t=defaultdict(Counter)
        for r in rows:
            if r[1]==H and r[4]>=.7: t[r[6]][r[3]]+=1
        for n,x in sorted(t.items(),key=lambda z:-sum(z[1].values())): print('  next',n,dict(x))
