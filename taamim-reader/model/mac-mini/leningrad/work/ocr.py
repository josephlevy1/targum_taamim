import cv2,numpy as np,subprocess,json,os
from seg import *
from concurrent.futures import ThreadPoolExecutor
def cons(r,y,P):
    # letter components for line centred y
    h=int(P*.62); top=max(0,y-h); sub=r[top:y+h+4]
    n,l,st,ce=cv2.connectedComponentsWithStats(sub,connectivity=8)
    out=np.zeros_like(sub); cy=y-top
    for i in range(1,n):
        x,yy,w,hh,ar=st[i]
        if hh>=9 and yy<cy+6 and yy+hh>cy+2 and ar>25: out[l==i]=1
    return out,top
def run(a):
    p,i,img=a; f=f'ln/{p}_{i}.png'
    im=cv2.copyMakeBorder(255-img*255,12,12,20,20,cv2.BORDER_CONSTANT,value=255)
    im=cv2.GaussianBlur(cv2.resize(im,None,fx=2.2,fy=2.2,interpolation=cv2.INTER_CUBIC),(3,3),0)
    cv2.imwrite(f,im)
    t=subprocess.run(['tesseract',f,'-','-l','heb','--psm','7','--dpi','300'],capture_output=True,text=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'},timeout=30).stdout.strip()
    return p,i,t
if __name__=='__main__':
    os.makedirs('ln',exist_ok=True); J=[]
    for p in B:
        r,pk,P,a=lines(p)
        for i,y in enumerate(pk): J.append((p,i,cons(r,y,P)[0]))
    with ThreadPoolExecutor(4) as ex: R_=list(ex.map(run,J))
    json.dump(R_,open('ocr.json','w'),ensure_ascii=False)
    for q in R_[:45]: print(*q)
