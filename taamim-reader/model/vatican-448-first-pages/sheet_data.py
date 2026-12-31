# 200 random Aramaic words with a colour crop from the original scan, mapped back through resize/crop/rotation
import pickle,json,numpy as np,cv2,random,os,base64
import vseg; from train import CL; from valign import loadv
rec,ar,P,A=pickle.load(open('vev.pkl','rb')); res=json.load(open('vsegs.json')); L=loadv(); F=vseg.F
random.seed(2027); S=[r for r in ar if len(r[1])>=2]; random.shuffle(S); S=S[:200]
need={int(r[0][0][1:3]) for r in S}; col={}
for p in need:
    img=cv2.imread(f'/tmp/taam/vat/pg/{p}.jpg'); H=int(round(img.shape[0]*F)); d,cs,w,H=vseg.columns(p); m=int(w/2+26); y0,y1=int(H*.10),int(H*.80)
    for ci,(r,b,pk,Pp,a,c) in enumerate(vseg.cols(p)):
        x0=max(0,c-m); W_=min(d.shape[1],c+m)-x0; pad=2*m-W_
        # rotated (scaled) -> original pixels
        M=cv2.getRotationMatrix2D((2*m/2,(y1-y0)/2),a,1); M3=np.vstack([M,[0,0,1]]); T=np.array([[1/F,0,(x0-pad)/F],[0,1/F,y0/F],[0,0,1]])@np.linalg.inv(M3)
        col[f'v{p}_{ci}']=(img,T,r)
out=[];key=[]; os.makedirs('sheet/img',exist_ok=True); Z=1.9
for n,(w,ii,t,a,c) in enumerate(S):
    img,T,r=col[w[0]]; q=[res[i] for i in ii]; y=q[0]['y']; X0=min(x['x0'] for x in q);X1=max(x['x1'] for x in q)
    half=max(105,(X1-X0)/2+38); cx=(X0+X1)/2; bx,by,bw,bh=cx-half,y-44,2*half,100
    s=2.0; A2=T@np.array([[1/s,0,bx],[0,1/s,by],[0,0,1]])
    im=cv2.warpAffine(img,A2[:2],(int(bw*s),int(bh*s)),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f'sheet/img/{n+1:03d}.jpg',im,[1,82])
    v=L[res[ii[0]]['k']]['v']
    out.append(dict(id=f'w{n+1:03d}',v=v.replace('Genesis:','Genesis '),t=''.join(L[res[i]['k']]['c'] for i in ii),p=int(w[0][1:3]),l=round((X0-bx)/bw*100,1),r=round((X1-bx)/bw*100,1),ar=round(bw/bh,3)))
    key.append(dict(id=f'w{n+1:03d}',model=[CL[k] for k in a],site=[CL[k] for k in t],siteraw=sorted({m for i in ii for m in L[res[i]['k']]['m']}-{'SOF_PASUK'}),conf=round(float(c),3)))
json.dump(out,open('sheet/words.json','w'),ensure_ascii=False); json.dump(key,open('sheet_key.json','w'))
print(len(out),sum(os.path.getsize('sheet/img/'+f) for f in os.listdir('sheet/img'))/1e6)
W=np.full((1000,1700,3),255,np.uint8)
for i in range(16):
    im=cv2.imread(f'sheet/img/{i+1:03d}.jpg'); im=im[:,:420]; y,x=(i//4)*220,(i%4)*425; W[y:y+im.shape[0],x:x+im.shape[1]]=im
    q=out[i]; w_=int(200*q['ar']); 
    for e in(q['l'],q['r']): cv2.line(W,(min(x+424,x+int(e/100*w_)),y),(min(x+424,x+int(e/100*w_)),y+199),(0,0,255),1)
cv2.imwrite('sc.png',W)
