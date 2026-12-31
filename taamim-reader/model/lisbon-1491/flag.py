# can the reading catch a wrong expected mark? swap in a plausible wrong mark and see if it is flagged
import pickle,numpy as np,random
from train import CL,CI
W,P,Y,bad=pickle.load(open('ev.pkl','rb')); random.seed(0)
sk={0,CI['OTHER']}; common=[CI[c] for c in('TIPEHA','MUNAH','ZAQEF_QATAN','ETNACHTA','PASHTA','QADMA','MAHAPAKH','MERKHA')]
words=[]
for w,ii in W.items():
    t={int(Y[i]) for i in ii}-sk
    if len(t)==1 and next(iter(t)) in common: words.append((ii,t))
freq=[next(iter(t)) for _,t in words]
for thr in(0,.5,.6,.7,.8):
    fa=hit=n=0
    for ii,t in words:
        if P[ii].max(1).min()<thr: continue
        n+=1; a={int(c) for c in P[ii].argmax(1)}-sk; fa+=a!=t
        wrong=next(iter(t))
        while wrong in t: wrong=random.choice(freq)
        hit+= a!={wrong}
    print(f'conf>={thr}: words {n}/{len(words)}  false alarms {fa/n:.3f}  wrong marks flagged {hit/n:.3f}')
