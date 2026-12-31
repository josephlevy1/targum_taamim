import cv2,numpy as np,sys,json
F=.75
def norm(p):
    g=cv2.imread(f'/tmp/taam/vat/pg/{p}.jpg'); g=cv2.resize(g,None,fx=F,fy=F,interpolation=cv2.INTER_AREA).astype(np.float32).min(2) if False else cv2.resize(g,None,fx=F,fy=F,interpolation=cv2.INTER_AREA)[:,:,1].astype(np.float32)
    bg=cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(g.astype(np.uint8),5),np.ones((31,31))),(0,0),12).astype(np.float32)
    d=np.clip(1-g/bg,0,1); return g,np.clip((d-.12)/.4,0,1)
def columns(p):
    g,d=norm(p); b=(d>.45).astype(np.float32); H,W=b.shape
    y0,y1=int(H*.15),int(H*.78); z=b[y0:y1].copy()
    w=int(440*F); pr=np.convolve(z.sum(0),np.ones(w),'same')
    pg=cv2.blur(g,(41,41))[H//3:2*H//3].mean(0)
    out=[]; q=pr.copy()
    for _ in range(3):
        c=int(q.argmax()); out.append(c); q[max(0,c-int(w*1.18)):c+int(w*1.18)]=0
    return d,sorted(out,reverse=True),w,H
def cols(p):
    d,cs,w,H=columns(p); R=[]
    y0,y1=int(H*.10),int(H*.80); m=int(w/2+26)
    for ci,c in enumerate(cs):
        s=d[y0:y1,max(0,c-m):c+m]
        if s.shape[1]<2*m: s=np.pad(s,((0,0),(2*m-s.shape[1],0)))
        best=None
        for a in np.arange(-3,3.01,.25):
            M=cv2.getRotationMatrix2D((s.shape[1]/2,s.shape[0]/2),a,1); r=cv2.warpAffine(s,M,(s.shape[1],s.shape[0]),flags=cv2.INTER_LINEAR)
            pr=r[:,30:-30].sum(1); sc=((pr[2:]-pr[:-2])**2).sum()
            if best is None or sc>best[0]: best=(sc,a,r)
        r=best[2]; b=(r>.45).astype(np.uint8)
        pr=np.convolve(b[:,30:-30].sum(1),np.ones(17)/17,'same')
        f=np.abs(np.fft.rfft(pr-pr.mean(),4096)); ks=np.arange(len(f)); ok=(ks>4096/64)&(ks<4096/44); P=4096/ks[ok][f[ok].argmax()]
        q=pr.copy(); pk=[]
        while q.max()>.3*np.percentile(pr,97):
            i=int(q.argmax()); pk.append(i); q[max(0,i-int(P*.65)):i+int(P*.65)]=0
        R.append((r,b,sorted(pk),P,best[1],c))
    return R
if __name__=='__main__':
    V=[]
    for p in map(int,sys.argv[1:]):
        for ci,(r,b,pk,P,a,c) in enumerate(cols(p)): 
            print(p,ci,c,round(P,1),a,len(pk),np.diff(pk).min(),np.diff(pk).max())
            if len(V)<3:
                v=cv2.cvtColor(255-(r*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
                for y in pk: cv2.line(v,(0,y),(v.shape[1],y),(0,0,255),1)
                V.append(v)
    cv2.imwrite('v.png',np.hstack(V)[:900])
