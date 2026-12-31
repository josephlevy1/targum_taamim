import torch,json,pickle,numpy as np,cv2
from refine import pairs,fitl
from valign import loadv,cons
SC=1.17; torch.set_num_threads(3); torch.manual_seed(0)
L=loadv(); C=pickle.load(open('vcols.pkl','rb')); bank={}
for k,i,a,b in json.load(open('vrg.json')):
    p,ci=k[1:].split('_'); r,bn,pk,P=C[(int(p),int(ci))]; im,top=cons(bn,pk[i],P); y=pk[i]-top+3
    R=np.pad(im,((40,40),(0,0)))[y+40-int(24*SC):y+40+int(24*SC)]; R=(cv2.resize(R.astype(np.float32),None,fx=1/SC,fy=1/SC,interpolation=cv2.INTER_AREA)>.5).astype(np.uint8)[:46]
    bank[(k,i)]=(im,0,a,b,np.pad(R,((0,46-R.shape[0]),(30,30))))
ok=[q for q in json.load(open('vsegs.json')) if q['lp']>-2.5]; X,Y=pairs(L,bank,ok,SC); m=fitl(X,Y,6); torch.save(m.state_dict(),'letters448.pt'); print(len(Y))
