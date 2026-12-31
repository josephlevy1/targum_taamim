import pickle,sys
from collections import Counter,defaultdict
from pick import L,W,R
ORD=sorted(W); cons=lambda w:''.join(L[i]['c'] for i in W[w]); lang=lambda w:L[W[w][0]]['lang']; ver=lambda w:L[W[w][0]]['v']
VH=defaultdict(list);VA=defaultdict(list)
for w in ORD: (VH if lang(w)=='he' else VA)[ver(w)].append(w)
def mk(w):
    if w not in R: return None
    q=R[w]
    return '+'.join(m for _,m,_ in q['mk']) or '-'
def phrases(seq):
    for v,ws in VA.items():
        c=[cons(w) for w in ws]
        for i in range(len(ws)-len(seq)+1):
            if all(x in s for x,s in zip(c[i:],seq)): yield v,ws,i
YY={'יי','ייי','יהוה','דיי'}
if __name__=='__main__':
    allq=list(phrases([{'מן'},{'קדם'},YY])); print('text total',len(allq)); al2=list(phrases([{'מן'},{'קדם'}])); print('min qodam any',len(al2))
    cov=[q for q in allq if q[1][q[2]] in R or q[1][q[2]+1] in R]; print('covered now',len(cov))
    for v,ws,i in cov: print(v,[ (cons(w),mk(w)) for w in ws[max(0,i-1):i+4]],'| HE',' '.join(cons(w) for w in VH[v])[:0],[ (cons(w),L[W[w][0]]['c'] and '+'.join(m for k in W[w] for m in L[k]['m'])) for w in VH[v] if cons(w) in('יהוה','מיהוה','מאת','מלפני','ליהוה','אלהים','מאלהים')])
