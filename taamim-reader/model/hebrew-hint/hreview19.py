# the same two readings for the 1,130 Vat.ebr.19 review words; the hint was learnt on Vat.ebr.448 only
import pickle,json,numpy as np,torch,btrain as B
from collections import Counter
from hint import *
import hint as HH
z=pickle.load(open('hint.pkl','rb')); H=Hint(); 
for a in('m','k','kk'): getattr(H,a).update(z[a])
D,got=pickle.load(open('w19x.pkl','rb')); ids=[d['id'] for d in D if d['id'] in got]
m=B.wide(); m(torch.zeros(2,1,B.H,B.W)); m.load_state_dict(torch.load('bm_mwide.pt',map_location='cpu',weights_only=True)); m=m.to(memory_format=torch.channels_last)
P=B.pred(m,torch.tensor(np.concatenate([got[i][1] for i in ids]))[:,None]).numpy().astype(float); o=np.cumsum([0]+[len(got[i][1]) for i in ids]); out=[]; by={d['id']:d for d in D}
nm=lambda q:[dict(letter=k,mark=CL2[m]) for k,m in q]
for n,i in enumerate(ids):
    w=got[i][0]; d=by[i]; a,h,c,f=read(H,w,P[o[n]:o[n+1]]); out.append(dict(id=i,v=d['v'],t=d['t'],p=d['p'],test=bool(d.get('test')),picture=nm(a),with_hint=nm(h),sureness=round(c,3),flag=f,hebrew=dict(words=[cons(x) for x in CTX[w][2]],mark=CTX[w][0],slot=CTX[w][1])))
json.dump(out,open('hint19.json','w'),ensure_ascii=False,indent=0); print(len(out),Counter(x['flag'] for x in out)); print('test',Counter(x['flag'] for x in out if x['test'])); print('mean sureness',np.mean([x['sureness'] for x in out]))
