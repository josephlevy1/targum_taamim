import json,os,re,struct,zlib,time
from concurrent.futures import ThreadPoolExecutor
from zidx import rng
Z='Leningrad_Codex_Color_images.zip'
J=[]
for n,m,crc,cs,us,o in json.load(open('idx_images.json')):
    k=re.search(r'_F(\d+)([AB])\.jpg$',n)
    if k and 1<=int(k[1])<=120: J.append((f'pg/{k[1]}{k[2]}.jpg',m,crc,cs,us,o))
def get(q):
    f,m,crc,cs,us,o=q
    if os.path.exists(f) and os.path.getsize(f)==us: return f,'have'
    for t in range(4):
        try:
            d=rng(Z,o,o+30+600+cs); assert d[:4]==b'PK\3\4'; nl,xl=struct.unpack('<HH',d[26:30]); d=d[30+nl+xl:][:cs]
            if m==8: d=zlib.decompress(d,-15)
            assert len(d)==us and zlib.crc32(d)==crc
            open(f+'.t','wb').write(d); os.replace(f+'.t',f); return f,'ok'
        except Exception as e: r=repr(e)[:200]; time.sleep(5*(t+1))
    return f,'FAIL '+r
with ThreadPoolExecutor(2) as ex:
    R=list(ex.map(get,J))
print(len(R),'wanted',sum(r[1] in('ok','have') for r in R),'ok',[r for r in R if r[1].startswith('FAIL')])
