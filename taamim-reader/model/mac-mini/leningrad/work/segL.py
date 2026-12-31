# Leningrad Codex page -> 3 straightened columns with line centres. Pages are numbered 2*folio-1 (A) and 2*folio (B).
import cv2,numpy as np,sys,os
F=float(os.environ.get('LF','.55')); K=F/.55   # K: sizes below are written for F=.55
PG=os.path.expanduser('~/taam-model-pilot/leningrad/pg')
def path(p): return f'{PG}/{(p+1)//2:03d}{"AB"[(p+1)%2]}.jpg'
def runs(c,gap): return np.split(c,np.nonzero(np.diff(c)>gap)[0]+1)
def cols(p):
    g=cv2.imread(path(p)); g=cv2.resize(g,None,fx=F,fy=F,interpolation=cv2.INTER_AREA)[:,:,1]
    bg=cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(g,5),np.ones((31,31))),(0,0),12).astype(np.float32); g=g.astype(np.float32)
    d=np.clip(1-g/np.maximum(bg,1),0,1); d=np.clip((d-.15)/.4,0,1); d[bg<110]=0
    H,W=d.shape; b=(d>.45).astype(np.uint8); y0,y1=int(H*.17),int(H*.80)
    # main-text letters only: the Masorah letters are about half as tall
    n,l,st,_=cv2.connectedComponentsWithStats(b[y0:y1]); x,y,w,h,a=st.T
    ok=(h>19*K)&(h<62*K)&(w>5*K)&(w<75*K)&(a>70*K*K); ok[0]=False; k=ok[l].astype(np.float32)
    cw=int(395*K); pr=np.convolve(k.sum(0),np.ones(cw),'same'); q=pr.copy(); cs=[]
    for _ in range(3):
        c=int(q.argmax()); cs.append(c); q[max(0,c-int(cw*1.15)):c+int(cw*1.15)]=0
    m=cw//2+int(24*K); R=[]
    for c in sorted(cs,reverse=True):
        kk=k[:,max(0,c-cw//2):c+cw//2]; py=np.convolve(kk.sum(1),np.ones(int(30*K))/(30*K),'same'); r=np.nonzero(py>.12*np.percentile(py,85))[0]
        r=max(runs(r,int(95*K)),key=len); t0,t1=max(0,y0+r[0]-int(40*K)),min(H,y0+r[-1]+int(45*K))
        s=np.pad(d,((0,0),(m,m)))[t0:t1,c:c+2*m]; best=None
        for a_ in np.arange(-3,3.01,.25):
            M=cv2.getRotationMatrix2D((s.shape[1]/2,s.shape[0]/2),a_,1); t=cv2.warpAffine(s,M,(s.shape[1],s.shape[0])); z=t[:,30:-30].sum(1); sc=((z[2:]-z[:-2])**2).sum()
            if best is None or sc>best[0]: best=(sc,a_,t)
        t=best[2]; bb=(t>.45).astype(np.uint8); z=np.convolve(bb[:,30:-30].sum(1),np.ones(int(17*K)|1)/17,'same')
        f=np.abs(np.fft.rfft(z-z.mean(),4096)); ks=np.arange(len(f)); o=(ks>4096/(64*K))&(ks<4096/(42*K)); P=4096/ks[o][f[o].argmax()]
        q2=z.copy(); pk=[]
        while q2.max()>.3*np.percentile(z,97):
            i=int(q2.argmax()); pk.append(i); q2[max(0,i-int(P*.65)):i+int(P*.65)]=0
        R.append((t,bb,sorted(pk),P,best[1],c))
    return R
if __name__=='__main__':
    for p in map(int,sys.argv[1:]):
        V=[]
        for ci,(t,b,pk,P,a,c) in enumerate(cols(p)):
            print(p,ci,'x',c,t.shape,'lines',len(pk),'P',round(P,1),'turn',a,'gaps',np.diff(pk).min(),np.diff(pk).max()); v=cv2.cvtColor(255-(t*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
            for y in pk: cv2.line(v,(0,y),(v.shape[1],y),(0,0,255),1)
            V.insert(0,np.pad(v,((0,1700-v.shape[0]),(0,12),(0,0))) if v.shape[0]<1700 else v[:1700])
        cv2.imwrite(f'v{p}.png',np.hstack(V))
