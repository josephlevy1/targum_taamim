# Aramaic word boxes in Vat.ebr.19, same form as the 448 words.json
import os,sys,pickle,json; os.environ['OMP_NUM_THREADS']='1'
import numpy as np,cv2,torch,torch.nn.functional as F,random
from collections import defaultdict
from multiprocessing import Pool
from cutp19 import crop; import cutp19 as C, seg19t; from cutp19 import L,RG,SC,cons,segment,ctr,AI
Wd=defaultdict(int)
for l in L: Wd[l['w']]+=1
FS=seg19t.F
@torch.no_grad()
def page(p):
    m=C.net(); t,_,_,_,a,(ox,oy)=seg19t.cols(p)[0]; R0=pickle.load(open(f'pre19/{p}.pkl','rb')); r,pk,P,_=R0[0]; assert t.shape==r.shape
    bn=(r>int(.45*255)).astype(np.uint8); M=np.vstack([cv2.getRotationMatrix2D((r.shape[1]/2,r.shape[0]/2),a,1),[0,0,1]]); T=np.array([[1/FS,0,ox/FS],[0,1/FS,oy/FS],[0,0,1.]])@np.linalg.inv(M); img=cv2.imread(f'/tmp/taam/vat/pg19/{p}.jpg'); H,W=img.shape[:2]; out=[]; G=cv2.resize(r,None,fx=1/SC,fy=1/SC,interpolation=cv2.INTER_AREA)
    for ci,pos,rg,rate in RG[p]:
        for i,(x,y_) in rg.items():
            im,top=cons(bn,pk[i],P); y=pk[i]-top+3; R=np.pad(im,((40,40),(0,0)))[y+40-int(24*SC):y+40+int(24*SC)]; R=(cv2.resize(R.astype(np.float32),None,fx=1/SC,fy=1/SC,interpolation=cv2.INTER_AREA)>.5).astype(np.uint8)[:46]
            R=np.pad(R,((0,46-R.shape[0]),(30,30))); n=R.shape[1]-60; xx=np.arange(0,n,2); xs=np.nonzero(im.sum(0))[0]
            if len(xs)<5: continue
            lp=np.repeat(F.log_softmax(m(torch.tensor(np.stack([R[3:43,k+13:k+47] for k in xx]),dtype=torch.float32)[:,None]),1).numpy(),2,0); lo,hi=max(0,xs[0]-2),min(im.shape[1],xs[-1]+3); N=hi-lo; idx=[AI[l['c']] for l in L[x:y_]]; n=len(lp)
            def score(ii,kk):
                j=np.arange(kk,N+1); x1=hi-(j-kk); x0=hi-j; c=np.clip((x0+x1)/2/SC if kk/SC<=40 else x1/SC-14,0,n-1).astype(int); return np.minimum(-lp[c,idx[ii]],6)*1.2
            q=segment(im,L[x:y_],score)
            if not q: continue
            v=[float(lp[min(n-1,max(0,int(ctr(a0,a1,SC)))),AI[L[j]['c']]]) for (a0,a1),j in zip(q[0],range(x,y_))]
            if np.mean(v)<=-1: continue
            ws=defaultdict(list)
            for (a0,a1),j,s in zip(q[0],range(x,y_),v): ws[L[j]['w']].append((a0,a1,j,s))
            for w,z in ws.items():
                l=L[z[0][2]]
                if l['lang']!='ar' or len(z)<2 or len(z)!=Wd[w] or np.mean([k[3] for k in z])<-.8 or min(k[3] for k in z)<-2.5: continue
                X0,X1=min(k[0] for k in z),max(k[1] for k in z)
                if X1-X0>34*len(z)+20: continue
                half=max(105,(X1-X0)/2+38); cx=(X0+X1)/2; Q=lambda u,vv:(T@np.array([u,vv,1.]))[:2]; c0=Q(cx,pk[i]+6); bw,bh=2*half/FS,100/FS; gx=int(round(max(0,min(W-bw,c0[0]-bw/2)))); gy=int(round(max(0,min(H-bh,c0[1]-bh/2)))); bw,bh=int(round(bw)),int(round(bh)); l_,r_=Q(X0,pk[i]+6)[0],Q(X1,pk[i]+6)[0]
                out.append(dict(v=l['v'].replace(':',' ',1),t=''.join(L[k[2]]['c'] for k in z),p=p,g=f'{gx},{gy},{bw},{bh}',ar=round(bw/bh,3),l=round((l_-gx)/bw*100,1),r=round((r_-gx)/bw*100,1),fit=round(float(np.mean([k[3] for k in z])),2),line=round(float(np.mean(v)),2),w=w,X=np.stack([crop(G,dict(x0=int(k[0]/SC),x1=int(k[1]/SC),y=int((pk[i]+3)/SC))) for k in sorted(z,key=lambda k:k[2])]).astype(np.uint8)))
    return out,(W,H)
if __name__=='__main__':
    D=json.load(open('/mnt/project-files/taamim-pilot/vatican19/words.json'))['words']; at={(d['p'],d['g'],d['t'],d['l']):d for d in D}
    with Pool(4) as P: R=P.map(page,sorted({d['p'] for d in D}))
    got={at[o['p'],o['g'],o['t'],o['l']]['id']:(o['w'],o['X']) for r,_ in R for o in r if (o['p'],o['g'],o['t'],o['l']) in at}
    print(len(D),len(got)); pickle.dump((D,got),open('w19x.pkl','wb'))
