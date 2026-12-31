# phrase-level crops + the existing model's reading for just the lines with מן קדם יי
import pairs448 as P4, lines as LN, pickle, numpy as np, cv2
from lines import *
Q=[(v,ws,i) for v,ws,i in phrases([{'מן'},{'קדם'},YY]) if all(LOC.get(w,(0,))[0] not in T0 for w in ws[i:i+3])]
need=defaultdict(set)
for v,ws,i in Q:
    for w in ws[max(0,i-1):i+4]:
        if w in LOC: p,ci,l=LOC[w]; need[p].add((ci,l))
RG2={p:[(ci,pos,{i:x for i,x in rg.items() if (ci,i) in s},rt) for ci,pos,rg,rt in P4.RG[p]] for p,s in need.items()}; P4.RG=RG2
import pick; R2={}
for p in RG2:
    d=defaultdict(list)
    for t in P4.page(p)[1]: d[(L[t[0]]['w'],t[2],t[3])].append(t)
    for (w,ci,y),ts in d.items(): R2[w]=(p,ci,y,min(t[4] for t in ts),max(t[5] for t in ts),'+'.join(P4.CL2[t[6]] for t in sorted(ts) if t[6]) or '-',min(t[7] for t in ts),len(ts)==len(W[w]))
pickle.dump((Q,R2),open('mq2.pkl','wb'))
def ph(ws,label,Z=2.6):
    g=[R2[w] for w in ws if w in R2]; rows=sorted({(x[0],x[1],x[2]) for x in g}); T=[]
    for p,ci,y in rows:
        s=[x for x in g if x[:3]==(p,ci,y)]; x0=min(x[3] for x in s)-10; x1=max(x[4] for x in s)+10; im=col(p,ci,y-32,y+40,Z); im=im[:,max(0,int(x0*Z)):int(x1*Z)]; T.append(im)
    if not T: return None
    H=T[0].shape[0]; im=np.hstack([z for t in T[::-1] for z in (t,np.full((H,8,3),(0,0,255),np.uint8))][:-1]); WW=780; im=im[:,-WW:]; im=cv2.copyMakeBorder(im,22,4,WW-im.shape[1]+4,4,cv2.BORDER_CONSTANT,value=(225,225,225)); cv2.putText(im,label,(4,16),0,.5,(0,0,200),1); return im
if __name__=='__main__':
    S=lambda m:m.replace('ZAQEF_QATAN','ZQ').replace('MERKHA','MER').replace('MUNAH','MUN').replace('TIPEHA','TIP').replace('ETNACHTA','ETN').replace('PASHTA','PSH')
    T=[]
    for k,(v,ws,i) in enumerate(Q):
        w3=ws[max(0,i-1):i+3]
        if sum(w in R2 for w in ws[i:i+3])<2: continue
        T.append(ph(w3,f'{k} {v} '+' '.join(S(R2[w][5]) if w in R2 else '?' for w in w3)))
    T=[t for t in T if t is not None]; print(len(T))
    for s in range(0,len(T),15): grid(T[s:s+15],f'mr{s//15}.png',3)
