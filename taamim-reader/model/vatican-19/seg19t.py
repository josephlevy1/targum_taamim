import cv2,numpy as np,sys
F=.8
def cols(p,d='/tmp/taam/vat/pg19'):
    g=cv2.imread(f'{d}/{p}.jpg'); H0=g.shape[0]; g=g[:int(H0*.94)]
    g=cv2.resize(g,None,fx=F,fy=F,interpolation=cv2.INTER_AREA)[:,:,1].astype(np.float32)
    bg=cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(g.astype(np.uint8),5),np.ones((31,31))),(0,0),12).astype(np.float32); d=np.clip(1-g/np.maximum(bg,1),0,1); s=np.clip((d-.15)/.4,0,1); s[bg<110]=0
    b=(s>.45).astype(np.uint8); H,W=b.shape
    # text block: letter-sized components only
    n,l,st,_=cv2.connectedComponentsWithStats(b); k=np.zeros_like(b)
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if 12<h<60 and 4<w<70 and a>40: k[l==i]=1
    px=np.convolve(k.sum(0),np.ones(40)/40,'same'); c=np.nonzero(px>.35*np.percentile(px,85))[0]
    # largest run
    r=np.split(c,np.nonzero(np.diff(c)>40)[0]+1); r=max(r,key=len); x0,x1=max(0,r[0]-25),min(W,r[-1]+25)
    py=np.convolve(k[:,x0:x1].sum(1),np.ones(40)/40,'same'); q=np.nonzero(py>.15*np.percentile(py,85))[0]; y0,y1=max(0,q[0]-45),min(H,q[-1]+45)
    OFF=(x0,y0); s=s[y0:y1,x0:x1]; best=None
    for a in np.arange(-3,3.01,.25):
        M=cv2.getRotationMatrix2D((s.shape[1]/2,s.shape[0]/2),a,1); t=cv2.warpAffine(s,M,(s.shape[1],s.shape[0])); pr=t[:,30:-30].sum(1); sc=((pr[2:]-pr[:-2])**2).sum()
        if best is None or sc>best[0]: best=(sc,a,t)
    t=best[2]; b=(t>.45).astype(np.uint8); pr=np.convolve(b[:,30:-30].sum(1),np.ones(17)/17,'same'); f=np.abs(np.fft.rfft(pr-pr.mean(),4096)); ks=np.arange(len(f)); ok=(ks>4096/72)&(ks<4096/44); P=4096/ks[ok][f[ok].argmax()]
    q=pr.copy(); pk=[]
    while q.max()>.25*np.percentile(pr,97):
        i=int(q.argmax()); pk.append(i); q[max(0,i-int(P*.65)):i+int(P*.65)]=0
    return [(t,b,sorted(pk),P,best[1],OFF)]
if __name__=='__main__':
    v=[]
    for p in map(int,sys.argv[1:]):
        t,b,pk,P,a,_=cols(p)[0]; print(p,t.shape,len(pk),round(P,1),a,np.diff(pk)); im=cv2.cvtColor(255-(t*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
        for y in pk: cv2.line(im,(0,y),(im.shape[1],y),(0,0,255),1)
        v.append(im)
    cv2.imwrite('v19.png',v[0])
