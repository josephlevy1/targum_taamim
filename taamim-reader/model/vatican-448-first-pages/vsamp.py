import pickle,json,numpy as np,cv2,random,sys
from train import CL; from valign import loadv
rec,ar,P,A=pickle.load(open('vev.pkl','rb')); res=json.load(open('vsegs.json')); C=pickle.load(open('vcols.pkl','rb')); L=loadv()
G={}
def orig(k,q0):  # colour crop is hard to map back through the rotation, so show the cleaned grey column
    p,ci=k[1:].split('_'); return C[(int(p),int(ci))][0]
random.seed(int(sys.argv[1])); S=[r for r in ar if r[2] or r[3]]; random.shuffle(S)
cw,ch=480,250; M=np.full((ch*6,cw*4),255,np.uint8); M=cv2.cvtColor(M,cv2.COLOR_GRAY2BGR); n=0; key=[]
for w,ii,t,a,c in S:
    r=orig(w[0],0); q=[res[i] for i in ii]; y=q[0]['y'];x0=min(x['x0'] for x in q);x1=max(x['x1'] for x in q)
    if x1-x0>150 or len(ii)<2: continue
    im=r[max(0,y-28):y+40,max(0,x0-4):x1+4]; g=cv2.resize(255-(im*255).astype(np.uint8),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)[:212,:474]
    Y,X=(n//4)*ch,(n%4)*cw; M[Y:Y+g.shape[0],X:X+g.shape[1]]=g[...,None]
    cv2.putText(M,f"{n+1} site:{'+'.join(CL[k] for k in t) or '-'} read:{'+'.join(CL[k] for k in a) or '-'}",(X+3,Y+236),0,.5,(0,0,200),1); cv2.rectangle(M,(X,Y),(X+cw-1,Y+ch-1),(150,150,150),1)
    key.append((L[res[ii[0]]['k']]['v'],''.join(L[res[i]['k']]['c'] for i in ii))); n+=1
    if n==24: break
cv2.imwrite(sys.argv[2],M); print(key)
