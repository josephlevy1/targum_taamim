# Read the 1,000 Vat.ebr.448 review words twice: from the picture alone, and with the hint. Learnt only on pages outside images 60-75.
import json,random,pickle,numpy as np
from collections import Counter,defaultdict
from hint import *; from hstat import words; from halign import VA,VH
from valign import loadv
R=words(pickle.load(open('read_mw.pkl','rb'))); R={w:r for w,r in R.items() if L[W[w][0]]['lang']=='ar'}; assert not any(60<=r['p']<=75 for r in R.values())
H=Hint().fit(R); pickle.dump(dict(m=dict(H.m),k=dict(H.k),kk=dict(H.kk),PI=PI,A=1.,S=.5,clear=.8),open('hint.pkl','wb'))
rec,ar,_,_=pickle.load(open('vev.pkl','rb')); res=json.load(open('vsegs.json')); O=loadv(); Pm=np.load('bp_mwide.npz')['p'].astype(float); Ps=np.load('bp_small.npz')['p']
random.seed(2027); S=[r for r in ar if len(r[1])>=2]; random.shuffle(S); S=S[:1000]
OV=defaultdict(list)
for l in O:
    if l['lang']=='ar' and l['w'] not in OV[l['v']]: OV[l['v']].append(l['w'])
OC=defaultdict(str)
for l in O: OC[l['w']]+=l['b']
import difflib
big=json.load(open('big/words.json')); out=[]; miss=0
nm=lambda q:[dict(letter=k,mark=CL2[m]) for k,m in q]
for n,(b,r) in enumerate(zip(big,S)):
    ii=r[1]; l0=O[res[ii[0]]['k']]; v=l0['v']; assert ''.join(O[res[i]['k']]['c'] for i in ii)==b['t']
    P=Pm[ii]; o=OV[v]; a=VA[v]; j=o.index(l0['w']); w=None
    for op,x0,x1,y0,y1 in difflib.SequenceMatcher(None,[OC[q] for q in o],[cons(q) for q in a],autojunk=False).get_opcodes():
        if x0<=j<x1:
            if op=='equal' or (op=='replace' and x1-x0==y1-y0): w=a[y0+j-x0]
            elif op=='replace':
                q=max(a[y0:y1],key=lambda u:difflib.SequenceMatcher(None,OC[o[j]],cons(u)).ratio()); w=q if difflib.SequenceMatcher(None,OC[o[j]],cons(q)).ratio()>=.6 else None
    if w is None: miss+=1; i,c=ink(P); h,f=i,'no Hebrew match'; he=None
    else:
        if ''.join(O[res[q]['k']]['b'] for q in ii)!=cons(w):   # another spelling: keep the letters as cut, borrow the Hebrew match
            n0=10**7+n; W[n0]=list(range(len(L),len(L)+len(ii))); L.extend(dict(O[res[q]['k']]) for q in ii); CTX[n0]=CTX[w]; w=n0
        i,h,c,f=read(H,w,P); he=dict(words=[cons(x) for x in CTX[w][2]],mark=CTX[w][0],slot=CTX[w][1])
    out.append(dict(id=b['id'],v=b['v'],t=b['t'],p=b['p'],picture=nm(i),with_hint=nm(h),sureness=round(c,3),flag=f,hebrew=he))
json.dump(out,open('hint448.json','w'),ensure_ascii=False,indent=0)
print('no match',miss,Counter(o['flag'] for o in out)); t=out[:200]; print('test set',Counter(o['flag'] for o in t))
print(Counter((o['picture'][0]['mark'] if o['picture'] else '-',o['with_hint'][0]['mark'] if o['with_hint'] else '-') for o in out if o['flag']=='changed by the hint').most_common(30))
for o in [o for o in out if o['flag']=='changed by the hint'][:0]+[o for o in out if o['flag'][:5]=='clear'][:12]: print(o['id'],o['v'],o['t'],o['picture'],'->',o['with_hint'],o['sureness'],o['flag'],o['hebrew'])
