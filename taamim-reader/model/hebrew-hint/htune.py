import sys,pickle,numpy as np,torch,cv2,btrain as B
from hint import *; from hstat import words
torch.set_num_threads(4)
R=words(pickle.load(open('read_mw.pkl','rb'))); R={w:r for w,r in R.items() if L[W[w][0]]['lang']=='ar'}
PG=sorted(int(f[3:-4]) for f in glob.glob('hc/*.npz')); TR={w:r for w,r in R.items() if r['p'] not in PG}; print('learn on',len(TR),'words; strength on',len(PG),'other pages')
H=Hint().fit(TR); pickle.dump((dict(H.m),dict(H.k),dict(H.kk)),open('hint_half.pkl','wb')); print({k:v.round(2) for k,v in H.k.items()})
m=B.wide(); m(torch.zeros(2,1,B.H,B.W)); m.load_state_dict(torch.load('bm_mwide.pt',map_location='cpu',weights_only=True)); m=m.to(memory_format=torch.channels_last)
X=[];J=[];
for p in PG: z=np.load(f'hc/{p}.npz'); X.append(z['X']);J+=[(p,int(j)) for j in z['j']]
X=np.concatenate(X); at={j:i for i,j in enumerate(J)}
T=[w for w,r in R.items() if r['p'] in set(PG) and ink(r['P'])[1]>=.93 and len(ink(r['P'])[0])<2 and all((r['p'],j) in at for j in W[w])]; print('clear words used as known answers',len(T))
rng=np.random.default_rng(1); T=[T[i] for i in rng.permutation(len(T))[:1500]]
ix=[at[R[w]['p'],j] for w in T for j in W[w]]; off=np.cumsum([0]+[len(W[w]) for w in T])
def worse(x,l):
    # fade, blur, shrink and rub out parts, as worn ink would be; the whole word gets the same damage
    o=np.empty_like(x)
    for a,b in zip(off[:-1],off[1:]):
        f=rng.uniform(.75-.17*l,1-.17*l); s=rng.uniform(.3,.6+.45*l)
        for i in range(a,b):
            y=cv2.GaussianBlur(x[i].astype(np.float32),(0,0),s)*f
            n=cv2.GaussianBlur(rng.standard_normal(y.shape).astype(np.float32),(0,0),2.2); y=y*(n<.21-.05*l)+rng.standard_normal(y.shape)*5*l; o[i]=np.clip(y,0,255).astype(np.uint8)
    return o
DM={l:B.pred(m,torch.tensor(worse(X[ix],l))[:,None]).numpy().astype(np.float64) for l in(1,2,3)}
mg=lambda q:{(k,QP[0] if x==QP[1] else x) for k,x in q}; mk=lambda q:{x for _,x in mg(q)}
for l,D in DM.items():
    P=[D[a:b] for a,b in zip(off[:-1],off[1:])]; tr=[ink(R[w]['P'])[0] for w in T]; c=np.array([ink(p)[1] for p in P]); i0=np.array([mk(ink(p)[0])==mk(t) for p,t in zip(P,tr)]); print('damage',l,'mean sureness',c.mean().round(2),'ink only right',i0.mean().round(3))
    for A in(1,):
        for S in(.25,.5,.75,1,1.4):
            q=[read(H,w,p,A,S) for w,p in zip(T,P)]; ok=np.array([mk(x[1])==mk(t) for x,t in zip(q,tr)]); full=np.mean([mg(x[1])==mg(t) for x,t in zip(q,tr)]); ch=np.array([x[3]=='changed by the hint' for x in q])
            dis=np.array([CTX[w][0]!=(CL2[t[0][1]] if t else 'NONE') and not(CTX[w][0]=='SILLUQ' and t and t[0][1]==2) for w,t in zip(T,tr)])
            print(f'  A{A} S{S} right {ok.mean():.3f} with letter {full:.3f} | changed {ch.sum()} fixed {(ok&~i0).sum()} broke {(~ok&i0).sum()} | where the Targum mark differs from the Hebrew ({dis.sum()}): ink {i0[dis].mean():.2f} hint {ok[dis].mean():.2f}')
