# python3 bev.py name...   same test words and rules as the first pilot; also takes name+name for an average
import numpy as np,json,sys
from collections import defaultdict
CL=['NONE','TIPEHA','MERKHA','MUNAH','ZAQEF_QATAN','ETNACHTA','PASHTA','QADMA','MAHAPAKH','REVIA','TEVIR','DARGA','GERESH','ZAQEF_GADOL','TELISHA_QETANA','OTHER']
R_=json.load(open('eval.json')); ST=2; sk={0,15}; Y=[q['y'] for q in R_]; W=defaultdict(list)
for i,q in enumerate(R_):
    if q['g'] and q['he']: W[(q['p'],q['i'],q['w'])].append(i)
def ev(P):
    if P.shape[1]>16: P=np.concatenate([P[:,:15],P[:,15:].sum(1,keepdims=True)],1)
    A=P.argmax(1); tp,fn,fp=[defaultdict(int) for _ in range(3)]; rec=[]
    for w,ii in W.items():
        if any(Y[i]==15 for i in ii): continue
        t={int(Y[i]) for i in ii}-sk; a={int(A[i]) for i in ii}-sk
        if any(R_[i]['mt'] for i in ii) and not R_[ii[0]]['end'] and not any('MERKHA' in R_[i]['m'] for i in ii): t-={ST};a-={ST}
        rec.append((P[ii].max(1).min(),t==a,w,ii,t,a))
        for c in t&a: tp[c]+=1
        for c in t-a: fn[c]+=1
        for c in a-t: fp[c]+=1
    rec.sort(key=lambda r:-r[0]); return rec,tp,fn,fp
if __name__=='__main__':
    R={}
    for n in sys.argv[1:]:
        P=sum(np.load(f'bp_{x}.npz')['p'] for x in n.split('+'))/len(n.split('+'))
        R[n]=ev(P)
    print(f"{'':15s}",*[f'{n[:16]:>18s}' for n in R])
    print(f"{'words':15s}",*[f'{len(r[0]):18d}' for r in R.values()]); print(f"{'exact':15s}",*[f'{np.mean([q[1] for q in r[0]]):18.3f}' for r in R.values()])
    for fr in(.3,.5,.7): print(f"{'top %.1f'%fr:15s}",*[f'{np.mean([q[1] for q in r[0][:int(fr*len(r[0]))]]):18.3f}' for r in R.values()])
    for c in range(1,15): print(f"{CL[c]:15s}",*[f"{r[1][c]/max(1,r[1][c]+r[2][c]):9.2f}/{r[1][c]/max(1,r[1][c]+r[3][c]):.2f}({r[1][c]+r[2][c]})" for r in R.values()])
