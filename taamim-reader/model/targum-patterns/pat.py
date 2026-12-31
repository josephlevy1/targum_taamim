from z2 import *; import base64
def im(w0,w1=None,left=0,right=6,Z=4):
    p,ci,l=LOC[w0]; y=pg(p)[1][ci][2][l]; a=col(p,ci,y-32,y+44,Z)
    return a
def crop_(w,left,Z=4):
    p,ci,l=LOC[w]; y=pg(p)[1][ci][2][l]; q=R[w]; return col(p,ci,y-32,y+44,Z)[:,int(max(0,(q['x0']-left)*Z)):int((q['x1']+8)*Z)]
b=lambda a:base64.b64encode(cv2.imencode('.jpg',a,[1,92])[1]).decode()
def phr(k): v,ws,i=Q[k]; return im(ws[i])
def wam(v,mark): r=next(r for r in A if r[0]==v and r[3]==mark); return crop_(r[10],96)
g=next(g for g in G if g[0]=='Genesis:22:7'); 
IT=[('1. מן קדם יי joined into one unit','Genesis 31:24','The scribe wrote two maqqafs (the thin strokes): מן־קדם־יי. Neither מן nor קדם has a mark. The connecting mark is on the word before, מימר.',phr(13),760),
('2. מן קדם יי with a break before it','Exodus 1:17','The word before (חיתא) has its own pausing mark, pashta. There is only one maqqaf, so קדם gets a munah and יי gets the zaqef qatan.',phr(24),760),
('3. ואמר next to a stressed syllable','Genesis 17:1','Before ליה, which is a single syllable, ואמר has merkha (a straight stroke).',wam('Genesis:17:1','MERKHA'),430),
('4. ואמר with a syllable in between','Genesis 24:56','Before להון, which has a syllable before the stress, ואמר has mahapakh (an angle).',wam('Genesis:24:56','MAHAPAKH'),430)]
h='<html><meta charset=utf8><style>body{margin:0;width:900px;font:18px/1.45 "Liberation Sans","FreeSerif",sans-serif;color:#222;background:#fff}main{padding:30px}h1{font-size:26px;margin:0 0 4px}h2{font-size:20px;margin:24px 0 2px}p{margin:0 0 8px;color:#444}img{display:block;border-radius:4px}.s{color:#777;font-weight:400;font-size:16px}</style><main><h1>How the scribe marks the Targum: two patterns</h1><p>From the manuscript Vat. ebr. 448. This is our reading, not an expert’s.</p>'+''.join(f'<h2>{t} <span class=s>{r}</span></h2><p>{d}</p><img width={w} src="data:image/jpeg;base64,{b(i)}">' for t,r,d,i,w in IT)+'<p style="margin-top:20px;font-size:14px">Images © Biblioteca Apostolica Vaticana</p></main></html>'
open('pat.html','w').write(h)
