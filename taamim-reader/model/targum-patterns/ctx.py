from excrop import *; from pick import L,W
SEL=[('d','Genesis:16:10','ויאמר'),('d','Genesis:48:18','ויאמר'),('d','Exodus:8:19','עמך'),('d','Genesis:49:17','ארח'),('d','Genesis:39:22','בבית'),('d','Genesis:47:13','ולחם'),('s','Genesis:14:2','מלך'),('s','Genesis:35:7','מזבח'),('s','Genesis:24:65','העבד'),('s','Genesis:16:7','עין'),('s','Exodus:4:9','לדם'),('s','Genesis:41:15','חלום')]
def ty(w): return ''.join(L[i]['c']+''.join(sorted((x for x in L[i]['nq'] if x not in '\u05bd\u05be'))) for i in W[w])
def cx(w,a=2,b=3): return [ty(x) for x in range(w-a,w+b+1) if x in W and L[W[x][0]]['v']==L[W[w][0]]['v'] and L[W[x][0]]['lang']==L[W[w][0]]['lang']]
P=[next(r for r in (diff if k=='d' else shift) if r[0]==v and r[3]==h) for k,v,h in SEL]
if __name__=='__main__':
    for r in P: print(r[0],r[5:9],'|',*cx(r[1]),'|',*cx(r[2]),r[11])
    T=[]
    for r in P[:6]+[P[6],P[7]]:
        t=[word(w,pad=14,Z=3) for w in r[1:3]]; W0=520; T.append(np.hstack([cv2.copyMakeBorder(i[:,:W0],2,2,2,W0+4-min(W0,i.shape[1]),cv2.BORDER_CONSTANT,value=(255,255,255)) for i in t]))
    cv2.imwrite('z.png',np.vstack([np.hstack(T[i:i+2]) for i in range(0,8,2)]))
