import struct,subprocess,json
B='https://archive.org/download/Leningrad_Codex_Color_Images/'
def rng(z,a,b): return subprocess.run(['curl','-fsSL','--retry','5','-r',f'{a}-{b}',B+z],capture_output=True,check=True).stdout
if __name__=='__main__':
    for z in ('images','jp2'):
        t=open(f'tail_{z}.bin','rb').read(); i=t.rfind(b'PK\5\6'); n,sz,off=struct.unpack('<HII',t[i+10:i+20]); d=rng(f'Leningrad_Codex_Color_{z}.zip',off,off+sz-1); L=[];p=0
        while d[p:p+4]==b'PK\1\2':
            m,=struct.unpack('<H',d[p+10:p+12]); crc,cs,us,nl,xl,cl=struct.unpack('<IIIHHH',d[p+16:p+34]); o,=struct.unpack('<I',d[p+42:p+46]); L.append((d[p+46:p+46+nl].decode('utf8','replace'),m,crc,cs,us,o)); p+=46+nl+xl+cl
        json.dump(L,open(f'idx_{z}.json','w')); print(z,n,len(L)); [print(q) for q in L[:12]+L[118:124]+L[236:262:3]+L[-4:]]
