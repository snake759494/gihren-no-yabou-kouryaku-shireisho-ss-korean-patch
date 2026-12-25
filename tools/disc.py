import sys,glob,os,struct
sys.stdout.reconfigure(encoding='utf-8')
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG=[f for f in glob.glob(os.path.join(os.path.dirname(W),'rom','*.bin')) if 'Track 1' in f][0]
def sec(f,l,n):
    f.seek(l*2352); r=f.read(n*2352)
    return b''.join(r[i+16:i+2064] for i in range(0,len(r),2352))
def walk(f,l,n,p=''):
    d=sec(f,l,(n+2047)//2048); i=0
    while i<len(d):
        L=d[i]
        if not L: i=(i//2048+1)*2048; continue
        r=d[i:i+L]; i+=L
        nm=r[33:33+r[32]]
        if nm in(b'\0',b'\1'): continue
        e=struct.unpack('<I',r[2:6])[0]; s=struct.unpack('<I',r[10:14])[0]; nm=nm.decode('ascii','replace').split(';')[0]
        if r[25]&2: yield from walk(f,e,s,p+nm+'/')
        else: yield p+nm,e,s,r[25],i-L
if __name__=='__main__':
    f=open(ORIG,'rb'); h=sec(f,0,1); print(h[:256])
    pv=sec(f,16,1); a=struct.unpack('<I',pv[158:162])[0]; b=struct.unpack('<I',pv[166:170])[0]
    for n,e,s,fl,_ in sorted(walk(f,a,b),key=lambda x:x[1]):
        d=sec(f,e,(s+2047)//2048)[:s]
        o=os.path.join(W,'fs',n); os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'wb').write(d)
        print(f'{e:7} {s:10} {fl:02x} {n}',d[:12].hex())
