import tseg,seg,json,os,cv2,numpy as np
from ocr import cons,run,ThreadPoolExecutor
from align import *
J=[];vis=None
os.makedirs('ln',exist_ok=True)
for p in seg.B:
    r,pk,P,a=seg.lines(p)
    if p==12:
        v=cv2.cvtColor(255-r*255,cv2.COLOR_GRAY2BGR)
        for y in pk: cv2.line(v,(0,y),(v.shape[1],y),(0,0,255),1)
        cv2.imwrite('t12.png',cv2.resize(v,None,fx=2.4,fy=2.4)[:1100])
    print(p,round(P,1),a,len(pk),end=' | ')
    for i,y in enumerate(pk): J.append((p,f'{i}',cons(r,y,P)[0]))
with ThreadPoolExecutor(2) as ex: R=list(ex.map(run,J))
R=[(p,int(i),t) for p,i,t in R]; json.dump(R,open('tocr.json','w'),ensure_ascii=False)
print()
L=load('ar'); o=lineranges(R,L); print(len(o),'of',len(R))
