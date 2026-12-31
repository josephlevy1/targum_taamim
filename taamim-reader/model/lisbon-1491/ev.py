import numpy as np,json
from train import *
L=load(); res=json.load(open('segs2.json')); P=np.zeros((len(res),len(CL)))
for f in range(5): z=np.load(f'f{f}.npz'); P[z['i']]=z['p']
Y=np.array([lab(L[q['k']]) for q in res]); A=P.argmax(1)
print('letters',len(Y),'letter acc %.3f'%(A==Y).mean(),'none-rate %.3f'%(Y==0).mean())
from collections import defaultdict
W=defaultdict(list)
for i,q in enumerate(res): W[(q['p'],L[q['k']]['w'])].append(i)
tp=defaultdict(int);fn=defaultdict(int);fp=defaultdict(int); ok=n=0; bad=[]
skip={0,CI['OTHER']}; ST=CI['MERKHA']
vend={L[k]['w'] for k in range(len(L)) if k+1==len(L) or L[k+1]['v']!=L[k]['v']}
for w,ii in W.items():
    t={Y[i] for i in ii}-skip; a={A[i] for i in ii}-skip
    if w[1] in vend and any(L[res[i]['k']]['m']==['SOF_PASUK'] for i in ii): pass
    if any(Y[i]==CI['OTHER'] for i in ii): continue
    if any('\u05bd' in L[res[i]['k']]['nq'] for i in ii) and w[1] not in vend and not any('MERKHA' in L[res[i]['k']]['m'] for i in ii): t-={ST};a-={ST}
    n+=1; ok+=t==a
    if t!=a: bad.append((w,ii,t,a))
    for c in t&a: tp[c]+=1
    for c in t-a: fn[c]+=1
    for c in a-t: fp[c]+=1
print('words',n,'exact %.3f'%(ok/n)); 
for c in range(1,len(CL)):
    if tp[c]+fn[c]: print(f"{CL[c]:15s} n={tp[c]+fn[c]:4d} recall {tp[c]/(tp[c]+fn[c]):.2f} precision {tp[c]/max(1,tp[c]+fp[c]):.2f}")
T,Fp,Fn=[sum(d.values()) for d in(tp,fp,fn)]; print('micro R %.3f P %.3f'%(T/(T+Fn),T/(T+Fp)))
pp=defaultdict(lambda:[0,0])
for w,ii in W.items(): pp[w[0]][1]+=1
for b in bad: pp[b[0][0]][0]+=1
C=[]
for w,ii in W.items():
    if any(Y[i]==CI['OTHER'] for i in ii): continue
    C.append((P[ii].max(1).min(),not any(b[0]==w for b in bad)))
C.sort(reverse=True)
for fr in(.5,.7,.8,.9): k=int(fr*len(C)); print('most confident',fr,'word acc %.3f'%np.mean([c[1] for c in C[:k]]),'thr %.2f'%C[k-1][0])
import pickle; pickle.dump((dict(W),P,Y,bad),open('ev.pkl','wb'))
print({k:round(a/b,2) for k,(a,b) in pp.items()})
