import pickle,cv2,base64,sys,excrop
from hint import CL2,cons,W,L
E=pickle.load(open('hex.pkl','rb')); SN=dict(TIPEHA='Ṭarḥa',MERKHA='Maʼarikh',MUNAH='Shofar holekh',ETNACHTA='Atnaḥ',ZAQEF_QATAN='Zaqef qaṭon',PASHTA='Qadma/Azla',QADMA='Qadma/Azla',MAHAPAKH='Shofar mehuppakh',REVIA='Raḇiyaʻ',TEVIR='Teḇir',DARGA='Darga',GERESH='Gerish',GERSHAYIM='Shene gerishin',ZAQEF_GADOL='Zaqef gadol',YETIV='Yetiḇ',TELISHA_QETANA='Talsa (Up)',TELISHA_GEDOLA='Talsa (Down)',SEGOL='Segolta',ZARQA='Zarqa',PAZER='Pazer gadol',OTHER='another mark',SILLUQ='Meteg / silluq',NONE='no mark',NOHEB='no match')
nm=lambda q:' + '.join(SN[CL2[m]] for _,m in q) or 'no mark'
b=lambda a:base64.b64encode(cv2.imencode('.jpg',a,[1,92])[1]).decode()
def cards(t,ix):
    h=''
    for n in ix:
        w,p,ci,y,x0,x1,(i,g,c,f),(hm,sl,hw,_)=E[t][n]; excrop.R[w]=dict(p=p,ci=ci,y=y,x0=x0,x1=x1); im=excrop.word(w,pad=16,up=42,dn=44,Z=4); v=L[W[w][0]]['v'].replace(':',' ',1)
        h+=f'<div class=c><div class=i><img src="data:image/jpeg;base64,{b(im)}"></div><b>{v} <span dir=rtl>{"".join(L[k]["c"] for k in W[w])}</span></b><table><tr><td>Picture alone<td>{nm(i)} ({c:.0%} sure)<tr><td>Hebrew <span dir=rtl>{" ".join("".join(L[k]["c"] for k in W[x]) for x in hw)}</span><td>{SN[hm]}<tr class=r><td>{"With the hint" if t=="changed" else "Kept, and flagged"}<td>{nm(g)}</table></div>'
    return h
A=eval(sys.argv[1]);B=eval(sys.argv[2])
open('hs.html','w').write('<html><meta charset=utf8><style>body{margin:0;width:1200px;font:17px/1.4 "Liberation Sans","FreeSerif",sans-serif;color:#222;background:#fff}main{padding:28px}h1{font-size:26px;margin:0 0 4px}h2{font-size:20px;margin:22px 0 8px}p{margin:0;color:#555}.g{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}.c{border:1px solid #ddd;border-radius:8px;padding:12px}.i{height:170px;display:flex;align-items:center;justify-content:center;overflow:hidden}.i img{max-width:100%;max-height:170px}table{width:100%;font-size:14px;border-spacing:0;margin-top:4px}td{padding:2px 0;vertical-align:top;width:50%}.r td{font-weight:700;color:#0a5c36}</style><main><h1>What the Hebrew hint does to the Targum readings</h1><p>Vat. ebr. 448, pages outside the review words. Not checked by an expert, so a changed reading can be wrong.</p><h2>Unclear picture: the hint changed the reading</h2><div class=g>'+cards('changed',A)+'</div><h2>Clear picture that differs from the Hebrew: kept, and flagged for a person</h2><div class=g>'+cards('clear',B)+'</div><p style="margin-top:18px;font-size:13px">Images © Biblioteca Apostolica Vaticana</p></main></html>')
