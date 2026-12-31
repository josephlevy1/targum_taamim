# apply Hebrew-trained model(s) to the Targum column; page-held-out fold per page
import seg,tseg,json,cv2,numpy as np,torch
import cut
from align import *; from ocr import cons
import train as T
def tdata():
    L=load('ar'); res=json.load(open('tsegs2.json')); ls={p:seg.lines(p) for p in seg.B}
    f=51/40; big={}; X=[]
    for q in res:
        p=q['p']
        if p not in big: r=ls[p][0]; big[p]=(cv2.resize(r.astype(np.float32),None,fx=f,fy=f,interpolation=cv2.INTER_LINEAR)>.5).astype(np.uint8)
        X.append(T.crop(big[p],dict(x0=int(q['x0']*f),x1=int(q['x1']*f),y=int(q['y']*f))))
    return L,ls,res,torch.tensor(np.stack(X),dtype=torch.float32)[:,None]
if __name__=='__main__':
    L,ls,res,X=tdata(); print(len(res)); pg=np.array([q['p'] for q in res]); P=np.zeros((len(res),len(T.CL)))
    for f in range(5):
        m=T.net(len(T.CL)); m(X[:2,:,6:-6,6:-6]); m.load_state_dict(torch.load(f'm{f}.pt')); m.eval()
        i=np.nonzero(np.isin(pg,T.FOLDS[f]))[0]; P[i]=T.pred(m,X[torch.tensor(i)]).numpy()
    np.save('tp.npy',P); pass
