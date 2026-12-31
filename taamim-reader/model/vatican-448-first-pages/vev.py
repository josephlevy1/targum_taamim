import numpy as np,json,pickle
from collections import defaultdict
from train import CL,CI,lab
from vtrain import *
L=loadv(); res=json.load(open('vsegs.json')); P=np.zeros((len(res),len(CL)))
for f in range(4): z=np.load(f'vf{f}.npz'); P[z['i']]=z['p']
g=good(res); Y=np.array([lab(L[q['k']]) for q in res]);A=P.argmax(1); ST=CI['MERKHA']; sk={0,CI['OTHER']}
vend={L[k]['w'] for k in range(len(L)) if k+1==len(L) or L[k+1]['v']!=L[k]['v'] or L[k+1]['lang']!=L[k]['lang']}
W=defaultdict(list)
for i,q in enumerate(res):
    if g[i]: W[(q['p'],q['i'],L[q['k']]['w'])].append(i)
print('good letters %.3f'%g.mean())
tp,fn,fp=[defaultdict(int) for _ in range(3)]; rec=[]; ar=[]
for w,ii in W.items():
    l0=L[res[ii[0]]['k']]
    if l0['lang']=='ar':
        t={CI.get(m,CI['OTHER']) for i in ii for m in L[res[i]['k']]['m'] if m!='SOF_PASUK'}; a={int(A[i]) for i in ii}-sk; ar.append((w,ii,t,a,P[ii].max(1).min())); continue
    if any(Y[i]==CI['OTHER'] for i in ii): continue
    t={int(Y[i]) for i in ii}-sk;a={int(A[i]) for i in ii}-sk
    if any('\u05bd' in L[res[i]['k']]['nq'] for i in ii) and w[2] not in vend and not any('MERKHA' in L[res[i]['k']]['m'] for i in ii): t-={ST};a-={ST}
    rec.append((P[ii].max(1).min(),t==a,w,ii,t,a))
    for c in t&a: tp[c]+=1
    for c in t-a: fn[c]+=1
    for c in a-t: fp[c]+=1
print('HEBREW words',len(rec),'exact %.3f'%np.mean([r[1] for r in rec]))
for c in range(1,len(CL)):
    if tp[c]+fn[c]: print(f"{CL[c]:15s} n={tp[c]+fn[c]:4d} recall {tp[c]/(tp[c]+fn[c]):.2f} precision {tp[c]/max(1,tp[c]+fp[c]):.2f}")
rec.sort(key=lambda r:-r[0])
for fr in(.3,.5,.7): k=int(fr*len(rec)); print('most confident',fr,'%.3f'%np.mean([r[1] for r in rec[:k]]),'thr %.2f'%rec[k-1][0])
x=[r for r in ar if r[2]]; print('ARAMAIC words',len(ar),'with site mark',len(x),'agree %.3f'%np.mean([r[2]-{16}==r[3] for r in x]),'words read as marked %.2f'%np.mean([bool(r[3]) for r in ar]))
pickle.dump((rec,ar,P,A),open('vev.pkl','wb'))
