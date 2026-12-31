import cv2,numpy as np,pickle,functools
import vseg
diff,shift,R=pickle.load(open('pick.pkl','rb')); F=.75; Z=2
@functools.lru_cache(8)
def pg(p): return cv2.imread(f'/tmp/taam/vat/pg/{p}.jpg'),vseg.cols(p)
def word(w,pad=10,up=50,dn=50,Z=Z):
    q=R[w]; g,cs=pg(q['p']); r,b,pk,P,a,c=cs[q['ci']]; h=cv2.resize(g,None,fx=F,fy=F).shape[0]; y0=int(h*.10); m=int(int(440*F)/2+26); xs=max(0,c-m); w2=r.shape[1]; off=0
    # column cut in the page, turned as the reader saw it, at Z times working size
    M=cv2.getRotationMatrix2D((w2/2,r.shape[0]/2),a,1); A=np.vstack([M,[0,0,1]]); page_w=int(g.shape[1]*F); real=min(c+m,page_w)-xs; off=w2-real
    T1=np.array([[F,0,-xs+off],[0,F,-y0],[0,0,1.]]); S=np.array([[Z,0,-(q['x0']-pad)*Z],[0,Z,-(q['y']-up)*Z],[0,0,1.]]); X=S@A@T1
    return cv2.warpAffine(g,X[:2],(int((q['x1']-q['x0']+2*pad)*Z),(up+dn)*Z),flags=cv2.INTER_CUBIC,borderValue=(255,255,255))
def sheet(rows,f,per=4):
    T=[]
    for n,r in enumerate(rows):
        a,b=word(r[1]),word(r[2]); W=310; c=[]
        for im in (a,b): im=im[:,:W]; c.append(cv2.copyMakeBorder(im,0,0,0,W-im.shape[1],cv2.BORDER_CONSTANT,value=(255,255,255)))
        t=np.hstack(c); t=cv2.copyMakeBorder(t,24,8,0,8,cv2.BORDER_CONSTANT,value=(230,230,230)); cv2.putText(t,f'{n} {r[0]} {r[5]} | {r[6]}',(4,17),0,.5,(0,0,200),1); T.append(t)
    while len(T)%per: T.append(np.full_like(T[0],255))
    cv2.imwrite(f,np.vstack([np.hstack(T[i:i+per]) for i in range(0,len(T),per)]))
if __name__=='__main__':
    dv=['Genesis:16:10','Genesis:48:18','Exodus:8:19','Genesis:39:22','Genesis:43:5','Genesis:49:17','Genesis:41:54','Exodus:12:29','Genesis:33:10','Genesis:47:13','Genesis:11:21','Exodus:4:18','Exodus:9:29','Genesis:16:11','Exodus:7:7','Genesis:49:24','Genesis:22:14','Exodus:10:12']
    d=[r for v in dv for r in diff if r[0]==v]; sheet(d,'d.png'); print([(i,r[3],r[4]) for i,r in enumerate(d)])
    sv=[('Genesis:16:7','עין'),('Genesis:14:2','מלך'),('Genesis:41:15','חלום'),('Genesis:35:7','מזבח'),('Genesis:24:65','העבד'),('Exodus:1:16','בת'),('Genesis:34:3','לב'),('Genesis:43:7','אח'),('Exodus:12:22','הדם'),('Exodus:4:9','לדם'),('Exodus:8:24','במדבר'),('Genesis:39:5','ברכת'),('Genesis:48:18','הבכר'),('Exodus:12:29','בכור'),('Genesis:24:22','זהב'),('Genesis:21:19','מים')]
    s=[next(r for r in shift if r[0]==v and r[3]==h) for v,h in sv]; sheet(s,'s.png'); print([(i,r[3],r[7],r[4],r[8]) for i,r in enumerate(s)])
