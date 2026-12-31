# page -> columns, line peaks, per-line OCR; cached in preL/{p}.pkl
import sys,os,pickle,time,subprocess
PRE=os.environ.get('LPRE','preL')
os.environ['OMP_THREAD_LIMIT']='1'
import cv2,numpy as np; cv2.setNumThreads(1)
import segL as vseg; from valign import cons
from multiprocessing import Pool
def ocr(ims,tag):
    fs=[]
    for i,im in enumerate(ims):
        f=f'lnx/{PRE}_{tag}_{i}.png'; g=cv2.copyMakeBorder(255-im*255,12,12,20,20,cv2.BORDER_CONSTANT,value=255)
        cv2.imwrite(f,cv2.GaussianBlur(cv2.resize(g,None,fx=2.2,fy=2.2,interpolation=cv2.INTER_CUBIC),(3,3),0)); fs.append(f)
    open(f'lnx/{PRE}_{tag}.txt','w').write('\n'.join(fs))
    # one tesseract process per column: model loads once
    t=subprocess.run(['tesseract',f'lnx/{PRE}_{tag}.txt','-','-l','heb','--psm','7','--dpi','300'],capture_output=True,text=True,timeout=300).stdout.split('\f')
    for f in fs+[f'lnx/{PRE}_{tag}.txt']: os.remove(f)
    return [x.strip() for x in t[:len(fs)]]
def one(p):
    o=f'{PRE}/{p}.pkl'
    if os.path.exists(o): return p,0,None
    t=time.time()
    try:
        R=[]
        for ci,(r,b,pk,P,a,c) in enumerate(vseg.cols(p)): R.append(((r*255).astype(np.uint8),pk,P,ocr([cons(b,y,P)[0] for y in pk],f'{p}_{ci}')))
        pickle.dump(R,open(o+'.t','wb')); os.rename(o+'.t',o); return p,time.time()-t,None
    except Exception as e: return p,time.time()-t,repr(e)
if __name__=='__main__':
    ps=[p for p in eval(sys.argv[1]) if os.path.exists(vseg.path(p))]; t=time.time()
    with Pool(4) as P:
        for p,s,e in P.imap_unordered(one,ps):
            if e: print(p,e,flush=True)
    print(len(ps),'pages',round(time.time()-t),'s')
