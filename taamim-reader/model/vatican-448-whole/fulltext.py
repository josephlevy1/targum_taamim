import re,json,unicodedata,xml.etree.ElementTree as ET
FIN=dict(zip('ךםןףץ','כמנפצ')); T='/tmp/taam/txt/'
MK={0x591:'ETNACHTA',0x592:'SEGOL',0x593:'SHALSHELET',0x594:'ZAQEF_QATAN',0x595:'ZAQEF_GADOL',0x596:'TIPEHA',0x597:'REVIA',0x598:'ZARQA',0x599:'PASHTA',0x59A:'YETIV',0x59B:'TEVIR',0x59C:'GERESH',0x59D:'GERESH',0x59E:'GERSHAYIM',0x59F:'PAZER_GADOL',0x5A0:'TELISHA_GEDOLA',0x5A1:'PAZER',0x5A3:'MUNAH',0x5A4:'MAHAPAKH',0x5A5:'MERKHA',0x5A6:'MERKHA_KEFULA',0x5A7:'DARGA',0x5A8:'QADMA',0x5A9:'TELISHA_QETANA',0x5AA:'YERAH',0x5AE:'ZARQA'}
BK=[('Gen','Genesis'),('Exod','Exodus'),('Lev','Leviticus'),('Num','Numbers'),('Deut','Deuteronomy')]
def letters(words,v,lang,w0):
    out=[]
    for i,s in enumerate(words):
        for ch in unicodedata.normalize('NFD',s):
            o=ord(ch)
            if 'א'<=ch<='ת': out.append(dict(c=ch,b=FIN.get(ch,ch),m=[],w=w0+i,v=v,lang=lang,nq=[]))
            elif not out: continue
            elif o in MK: out[-1]['m'].append(MK[o])
            elif 0x5B0<=o<=0x5C7: out[-1]['nq'].append(ch)
    return out
def load():
    L=[];w=0
    for x,b in BK:
        onk=json.load(open(T+f'onk_{b}.json'))['text']; root=ET.parse(T+f'mh/package/wlc/{x}.xml').getroot(); ns='{'+root.tag.split('}')[0][1:]+'}'
        for vs in root.iter(ns+'verse'):
            _,c,n=vs.attrib['osisID'].split('.'); c,n=int(c),int(n); ws=[]
            for e in vs:
                if e.tag==ns+'w': ws.append(''.join(e.itertext()).replace('/',''))
            v=f'{b}:{c}:{n}'; q=letters(ws,v,'he',w); w+=len(ws); L+=q
            t=onk[c-1][n-1] if c<=len(onk) and n<=len(onk[c-1]) else ''
            t=re.sub(r'<[^>]*>|\([^)]*\)|\[[^\]]*\]',' ',t).replace('־',' ').split(); L+=letters(t,v,'ar',w); w+=len(t)
    return L
if __name__=='__main__':
    from collections import Counter; import pickle
    L=load(); pickle.dump(L,open('full.pkl','wb')); print(len(L),Counter(l['lang'] for l in L),Counter(m for l in L for m in l['m'])); print(sum(len(l['m'])>1 for l in L))
    from valign import loadv
    O=loadv(); a={}; 
    for l in L: a.setdefault((l['v'],l['lang']),[]).append(l)
    d={}
    for l in O: d.setdefault((l['v'],l['lang']),[]).append(l)
    n=k=mm=0
    for key,x in d.items():
        y=a[key]; n+=1
        if ''.join(q['b'] for q in x)==''.join(q['b'] for q in y): k+=1; mm+=sum(p['m']!=q['m'] and key[1]=='he' and 'SOF_PASUK' not in p['m'] for p,q in zip(x,y))
    print('verses',n,'same letters',k,'letters with other marks',mm)
