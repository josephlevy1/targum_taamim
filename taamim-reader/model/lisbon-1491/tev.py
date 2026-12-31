import numpy as np,json
from collections import defaultdict
from train import CL,CI
from align import *
L=load('ar'); res=json.load(open('tsegs2.json')); P=np.load('tp.npy')
W=defaultdict(list)
for i,q in enumerate(res): W[(q['p'],q['i'],L[q['k']]['w'])].append(i)
n=same=0; hi=his=0; dis=[]
base=defaultdict(int)
for w,ii in W.items():
    t={m for i in ii for m in L[res[i]['k']]['m']}-{'SOF_PASUK'}
    A=P[ii]
    a={CL[k] for k in A.argmax(1)}-{'NONE','OTHER'}; c=A.max(1).min()
    if not t: continue
    n+=1; same+=t==a
    if c>.8: hi+=1; his+=t==a
    if c>.8 and t!=a: dis.append((w,ii,sorted(t),sorted(a)))
print('targum words with expected mark',n,'agree %.3f'%(same/n),'confident',hi,'agree %.3f'%(his/max(1,hi)),'dis',len(dis))
json.dump(dis,open('tdis.json','w'))
