import numpy as np,glob,cv2,sys
C={8:'mahapakh',9:'reḇiyaʻ',10:'teḇir',11:'darga'}; rng=np.random.default_rng(1)
def ld(d,k=1):
    z=[np.load(x) for x in sorted(glob.glob(d+'/*.npz'))[::k]]; return np.concatenate([q['X'] for q in z]),np.concatenate([q['y'] for q in z]),np.concatenate([q['lp'] for q in z])
rows=[]
for d,k in [a.split(':') for a in sys.argv[2:]]:
    X,y,lp=ld(d,int(k)); M=X[(y==0)&(lp>-.3)].astype(float)/255; r=M.mean((0,2)); r_=np.nonzero(r>.5*r.max())[0]
    print(d,X.shape,X.dtype,'ink',round(M.mean(),4),'body rows',r_[0],r_[-1],'centre',round((r*np.arange(82)).sum()/r.sum(),1),'lp',round(float(lp.mean()),3),'share<-1',round(float((lp<-1).mean()),3),'bins',np.bincount(y,minlength=22).tolist())
    for c in C:
        i=np.nonzero((y==c)&(lp>-1.5))[0]; i=rng.choice(i,min(14,len(i)),replace=False); t=[np.pad(255-X[j],1,constant_values=150) for j in i]; t+=[np.full((84,82),255,np.uint8)]*(14-len(t)); rows.append(np.hstack(t))
    rows.append(np.zeros((5,14*82),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack(rows))
