import numpy as np, cv2, json
R='/home/user/targum_taamim/data/imports/manuscripts/hebrewbooks_45803/raw-pages/'
B={6:(80,232,118,342),7:(165,315,122,330),8:(80,232,118,298),9:(168,322,122,298),10:(75,232,118,358),11:(163,316,125,365),12:(75,232,125,370),13:(173,320,125,362),14:(75,232,122,358),15:(165,316,125,358),16:(75,232,122,358),17:(165,318,122,358),18:(80,235,122,308),19:(170,318,122,325),20:(75,232,122,425)}
S=1280/395
def page(p):
    g=cv2.imread(R+f'p{p:04d}.png',0); return (g<128).astype(np.uint8)
def lines(p):
    im=page(p); H,W=im.shape; s=W/395
    x0,x1,y0,y1=[int(v*s) for v in B[p]]; x0-=8;x1+=8;y0-=14;y1+=22
    c=im[y0:y1,x0:x1]
    # deskew by projection sharpness
    best=None
    for a in np.arange(-2,2.01,.25):
        M=cv2.getRotationMatrix2D((c.shape[1]/2,c.shape[0]/2),a,1)
        r=cv2.warpAffine(c*255,M,(c.shape[1],c.shape[0]))
        pr=r.sum(1)/255.; sc=((pr[1:]-pr[:-1])**2).sum()
        if best is None or sc>best[0]: best=(sc,a,r)
    _,a,r=best; r=(r>127).astype(np.uint8)
    pr=np.convolve(r.sum(1),np.ones(15)/15,'same')
    # periodic peaks
    f=np.abs(np.fft.rfft(pr-pr.mean(),4096)); per=4096/np.arange(1,len(f)+1).astype(float)
    ks=np.arange(len(f)); ok=(ks>4096/60)&(ks<4096/38); k=ks[ok][f[ok].argmax()]; P=4096/k
    pk=[]; q=pr.copy()
    while q.max()>.35*pr.max():
        i=int(q.argmax()); pk.append(i); q[max(0,i-int(P*.62)):i+int(P*.62)]=0
    return r,sorted(pk),P,a
if __name__=='__main__':
    for p in B:
        r,pk,P,a=lines(p); print(p,r.shape,round(P,1),a,len(pk),np.diff(pk))
    r,pk,P,a=lines(12); v=cv2.cvtColor(255-r*255,cv2.COLOR_GRAY2BGR)
    for y in pk: cv2.line(v,(0,y),(v.shape[1],y),(0,0,255),1)
    cv2.imwrite('l12.png',cv2.resize(v,None,fx=2,fy=2))
