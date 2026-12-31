import json,glob,os,numpy as np,cv2,sys,pickle
import align; from align import FIN,norm,nw
from ocr import run,ThreadPoolExecutor
import vseg
PAGES=list(range(60,76))
def loadv():
    L=[]; w=0; vs=[]
    for f in ('Genesis:20','Genesis:28','Genesis:34'): vs+=json.load(open(f'/tmp/taam/vat/ex_{f}.json'))['data']
    for v in vs:
        for col in('he','ar'):
            ed={}
            for t in v['edited'] or v['generated']: ed.setdefault((t['position']['tokenIndex'],t['position']['letterIndex']),[]).append(t['name'])
            for ti,t in enumerate(v['verse']['hebrewTokens' if col=='he' else 'aramaicTokens']):
                cuts=set();mt=set();k=0
                for ch in t.get('surface',''):
                    if 'א'<=ch<='ת': k+=1
                    elif ch in '־-': cuts.add(k)
                    elif ch=='\u05bd': mt.add(k-1)
                cc=-1
                for li,l in enumerate(t['letters']):
                    c=l['baseChar']
                    if not 'א'<=c<='ת': continue
                    cc+=1
                    if cc in cuts and cc: w+=1
                    m=[x['name'] for x in l['taamim']] if col=='he' else ed.get((ti,li),[])
                    L.append(dict(c=c,b=FIN.get(c,c),m=m,w=w,v=v['verse']['id'],lang=col,nq=l['niqqud']+(['\u05bd'] if col=='he' and cc in mt else [])))
                w+=1
    return L
def cons(b,y,P):
    h=int(P*.62); top=max(0,y-h); sub=b[top:y+h+6]; n,l,st,_=cv2.connectedComponentsWithStats(sub,connectivity=8); out=np.zeros_like(sub); cy=y-top
    for i in range(1,n):
        x,yy,w,hh,ar=st[i]
        if hh>=12 and yy<cy+8 and yy+hh>cy+5 and ar>45: out[l==i]=1
    return out,top
if __name__=='__main__':
    C={}; J=[]
    for p in PAGES:
        for ci,(r,b,pk,P,a,c) in enumerate(vseg.cols(p)):
            C[(p,ci)]=(r,b,pk,P)
            for i,y in enumerate(pk): J.append((f'v{p}_{ci}',i,cons(b,y,P)[0]))
    pickle.dump(C,open('vcols.pkl','wb'))
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(run,J))
    json.dump(R,open('vocr.json','w'),ensure_ascii=False)
    L=loadv(); print(len(L),'letters',len(R),'lines'); print([t for _,_,t in R[46:54]])
    rg=align.lineranges(R,L); json.dump([[k[0],k[1],*v] for k,v in rg.items()],open('vrg.json','w')); print(len(rg))
