import base64
from ctx import *
NM=dict(MAHAPAKH='mahapakh',MERKHA='merkha',DARGA='darga',ETNACHTA='etnachta',TIPEHA='tipeha',MUNAH='munah',ZAQEF_QATAN='zaqef qatan'); SG=dict(MAHAPAKH='\u05a4',MERKHA='\u05a5',DARGA='\u05a7',ETNACHTA='\u0591',TIPEHA='\u0596',MUNAH='\u05a3',ZAQEF_QATAN='\u0594')
Z=3; pad=12; up=36; dn=44
import cutp,pickle as pk
RD=pk.load(open('read.pkl','rb'))
def cell(w,mark,k,lang):
    im=word(w,pad,up,dn,Z); q=R[w]; ts=sorted(t for t in RD[q['p']] if L[t[0]]['w']==w and t[2]==q['ci'] and t[3]==q['y']); cx_=((ts[k][4]+ts[k][5])/2-q['x0']+pad)/(q['x1']-q['x0']+2*pad)*100
    b=base64.b64encode(cv2.imencode('.jpg',im,[1,93])[1]).decode(); ab=mark=='ZAQEF_QATAN'; tri=f'<div class="t {"dn" if ab else "upp"}" style="left:{cx_:.1f}%"></div>'
    c=L[W[w][k]]['c']; ph=' '.join(f'<b>{ty(x)}</b>' if x==w else ty(x) for x in range(w-1,w+3) if x in W and L[W[x][0]]['v']==L[W[w][0]]['v'] and L[W[x][0]]['lang']==lang)
    return f'<div class=c><div class=l>{"Hebrew" if lang=="he" else "Targum"}</div><div class=iw style="width:{im.shape[1]*.54:.0f}px">{tri if ab else ""}<img src="data:image/jpeg;base64,{b}">{"" if ab else tri}</div><div class=m><b>{NM[mark]}</b> on the <span class=h>{c}</span></div><div class="ph h" dir=rtl>{ph}</div></div>'
def row(n,r):
    b,c,v=r[0].split(':'); return f'<div class=r><div class=n>{n}. {b} {c}:{v}<span>manuscript image {r[11]}</span></div><div class=p>{cell(r[1],r[5],r[7],"he")}{cell(r[2],r[6],r[8],"ar")}</div></div>'
A=[P[0],P[1],P[2],P[4]]; B=[P[6],P[7],P[8],P[9]]
css='''body{margin:0;background:#fff;color:#222;font:17px/1.4 "Liberation Sans",sans-serif;width:1240px}main{padding:34px}h1{font-size:28px;margin:0 0 6px}h2{font-size:21px;margin:30px 0 4px}p{margin:0 0 10px;color:#444}.g{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px}.r{border:1px solid #ccc;border-radius:8px;padding:12px 14px}.n{font-weight:700;margin-bottom:6px}.n span{float:right;font-weight:400;color:#777;font-size:14px}.p{display:flex;flex-direction:row-reverse;justify-content:space-around;gap:10px}.c{text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:flex-end}.l{color:#666;font-size:15px}.iw{position:relative}.iw img{width:100%;display:block;border-radius:3px}.t{position:relative;width:0;height:0;margin:3px 0 3px -8px;border-left:8px solid transparent;border-right:8px solid transparent}.upp{border-bottom:11px solid #c22}.dn{border-top:11px solid #c22}.h{font-family:"FreeSerif";font-size:23px}.ph{color:#666;font-size:21px;white-space:nowrap}.ph b{color:#111}.m{margin-top:2px}'''
h=f'''<html><meta charset=utf8><style>{css}</style><main><h1>Hebrew and Targum marks side by side: 8 examples</h1><p>Each pair comes from the same page of the manuscript Vat. ebr. 448. The red arrow points to the letter the mark belongs to; the mark itself often sits slightly to its left. The marks named here are our reading, not an expert’s. Typed words follow printed editions, so spelling can differ from the scribe’s.</p>
<h2>A. The words match, but the mark is different</h2><p>Question: does a difference like this mean something, or does it just follow from the different wording?</p><div class=g>{"".join(row(i+1,r) for i,r in enumerate(A))}</div>
<h2>B. The mark is the same, but on a different letter</h2><p>Question: does the mark move because the stress in the Aramaic word falls elsewhere?</p><div class=g>{"".join(row(i+5,r) for i,r in enumerate(B))}</div><p style="margin-top:18px;font-size:14px">Images © Biblioteca Apostolica Vaticana</p></main></html>'''
open('ex.html','w').write(h)
