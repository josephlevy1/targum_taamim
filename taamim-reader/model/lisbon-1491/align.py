import json,re,numpy as np
from collections import Counter
FIN=dict(zip('ךםןףץ','כמנפצ'))
def norm(s): return ''.join(FIN.get(c,c) for c in s if 'א'<=c<='ת')
def load(col='he'):
    L=[]  # letters: base, final-form char, marks, word id
    d=json.load(open('/tmp/taam/ex/gen.json'))['data']; w=0
    for v in d:
        toks=v['verse']['hebrewTokens' if col=='he' else 'aramaicTokens']
        ed={}
        if col!='he':
            for t in v['edited'] or v['generated']: ed.setdefault((t['position']['tokenIndex'],t['position']['letterIndex']),[]).append(t['name'])
        for ti,t in enumerate(toks):
            cuts=set(); k=0
            for ch in t.get('surface',''):
                if 'א'<=ch<='ת': k+=1
                elif ch in '־-': cuts.add(k)
            seen=0; mt=set(); kk=0
            for ch in t.get('surface',''):
                if 'א'<=ch<='ת': kk+=1
                elif ch=='\u05bd': mt.add(kk-1)
            cc=-1
            for li,l in enumerate(t['letters']):
                c=l['baseChar']
                if 'א'<=c<='ת':
                    cc+=1
                    if seen in cuts and seen: w+=1; cuts.discard(seen)
                    seen+=1
                if not 'א'<=c<='ת':
                    if c in '־-': w+=1
                    continue
                m=[x['name'] for x in l['taamim']] if col=='he' else ed.get((ti,li),[])
                L.append(dict(c=c,b=FIN.get(c,c),m=m,w=w,v=v['verse']['id'],nq=l['niqqud']+(['\u05bd'] if col=='he' and cc in mt else [])))
            w+=1
    return L
def nw(a,b):
    # semi-global: a (ocr) fully, free ends in b
    n,m=len(a),len(b); B=np.frombuffer(b.encode('utf-16-le'),np.uint16)
    D=np.zeros((n+1,m+1),np.int32); D[:,0]=np.arange(n+1)*2; T=np.zeros((n+1,m+1),np.int8)
    idx=np.arange(m+1)
    for i in range(1,n+1):
        s=np.where(B==ord(a[i-1]),-2,2)
        d=D[i-1,:-1]+s; u=D[i-1,1:]+2
        r=np.concatenate([[D[i,0]],np.minimum(d,u)]); t=np.concatenate([[1],np.where(d<=u,0,1)])
        acc=np.minimum.accumulate(r-2*idx)+2*idx
        T[i]=np.where(acc<r,2,t); D[i]=acc
    j=int(D[n].argmin()); i=n; mp={}
    end=j
    while i>0:
        if T[i,j]==0 and j>0: mp[i-1]=j-1;i-=1;j-=1
        elif T[i,j]==1 or j==0: i-=1
        else: j-=1
    return mp
def lineranges(ocr,L):
    """returns {(p,i):(start,end)} letter ranges in L"""
    txt=''.join(l['b'] for l in L); out={}
    byp={}
    for p,i,t in ocr: byp.setdefault(p,[]).append((i,norm(t)))
    for p,ls in byp.items():
        a=''.join(t for _,t in ls); own=[i for i,t in ls for _ in t]
        mp=nw(a,txt); ex={k:v for k,v in mp.items() if a[k]==txt[v]}
        rate=len(ex)/len(a); rows=[]
        for i,t in ls:
            js=[v for k,v in ex.items() if own[k]==i]
            rows.append((i,min(js) if js else None,max(js) if js else None,len(js)/max(1,len(t)),len(t)))
        good=[r for r in rows if r[3]>.5 and r[4]>=6]
        # snap boundaries to word starts
        for k,(i,s,e,_,_) in enumerate(good):
            while s>0 and L[s-1]['w']==L[s]['w']: s-=1
            while e+1<len(L) and L[e+1]['w']==L[e]['w']: e+=1
            out[(p,i)]=[s,e+1]
        ks=[k for k in out if k[0]==p]
        for k0,k1 in zip(ks,ks[1:]):
            if k1[1]==k0[1]+1 and out[k0][1]!=out[k1][0]:
                gap=(out[k0][1],out[k1][0]); print('gap',k0,gap,txt[min(gap):max(gap)])
        print(p,'match %.2f'%rate,len(ks),L[out[ks[0]][0]]['v'],L[out[ks[-1]][1]-1]['v'])
    return out
if __name__=='__main__':
    L=load(); print(len(L),Counter(m for l in L for m in l['m']))
    o=lineranges(json.load(open('ocr.json')),L); print(len(o))
