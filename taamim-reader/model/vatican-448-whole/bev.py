# same words and rules as vev.py; python3 bev.py name...
import numpy as np,json,sys
from collections import defaultdict
from train import CL,CI,lab
from vtrain import loadv,good
L=loadv(); res=json.load(open('vsegs.json')); g=good(res); ST=CI['MERKHA']; sk={0,15}
vend={L[k]['w'] for k in range(len(L)) if k+1==len(L) or L[k+1]['v']!=L[k]['v'] or L[k+1]['lang']!=L[k]['lang']}
Y=np.array([lab(L[q['k']]) for q in res]); W=defaultdict(list)
for i,q in enumerate(res):
    if g[i] and L[q['k']]['lang']=='he': W[(q['p'],q['i'],L[q['k']]['w'])].append(i)
def ev(P):
    if P.shape[1]>16: P=np.concatenate([P[:,:15],P[:,15:].sum(1,keepdims=True)],1)
    A=P.argmax(1); tp,fn,fp=[defaultdict(int) for _ in range(3)]; rec=[]
    for w,ii in W.items():
        if any(Y[i]==15 for i in ii): continue
        t={int(Y[i]) for i in ii}-sk; a={int(A[i]) for i in ii}-sk
        if any('\u05bd' in L[res[i]['k']]['nq'] for i in ii) and w[2] not in vend and not any('MERKHA' in L[res[i]['k']]['m'] for i in ii): t-={ST};a-={ST}
        rec.append((P[ii].max(1).min(),t==a,w,ii,t,a))
        for c in t&a: tp[c]+=1
        for c in t-a: fn[c]+=1
        for c in a-t: fp[c]+=1
    rec.sort(key=lambda r:-r[0]); return rec,tp,fn,fp
if __name__=='__main__':
    R={}
    for n in sys.argv[1:]:
        if n=='old':
            P=np.zeros((len(res),16))
            for f in range(4): z=np.load(f'vf{f}.npz'); P[z['i']]=z['p']
        else: P=sum(np.load(f'bp_{x}.npz')['p'] for x in n.split('+'))/len(n.split('+'))
        R[n]=ev(P)
    print(f"{'':15s}",*[f'{n[:16]:>18s}' for n in R])
    print(f"{'words':15s}",*[f'{len(r[0]):18d}' for r in R.values()]); print(f"{'exact':15s}",*[f'{np.mean([q[1] for q in r[0]]):18.3f}' for r in R.values()])
    for fr in(.3,.5,.7): print(f"{'top %.1f'%fr:15s}",*[f'{np.mean([q[1] for q in r[0][:int(fr*len(r[0]))]]):18.3f}' for r in R.values()])
    for c in range(1,15): print(f"{CL[c]:15s}",*[f"{r[1][c]/max(1,r[1][c]+r[2][c]):9.2f}/{r[1][c]/max(1,r[1][c]+r[3][c]):.2f}({r[1][c]+r[2][c]})" for r in R.values()])
