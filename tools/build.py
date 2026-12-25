# out/ 의 결과물을 넣어 디스크 이미지를 만든다
import sys,os,glob,struct,shutil; sys.path.insert(0,'tools')
from idx import *; import numpy as np, disc
NAME='Kidou Senshi Gundam - Gihren no Yabou - Kouryaku Shireisho (Korean)'
f=np.zeros(256,np.uint8); b=np.zeros(256,np.uint8); e=np.zeros(256,np.uint32)
for i in range(256):
    j=(i<<1)^(0x11d if i&0x80 else 0); f[i]=j&255; b[i^(j&255)]=i; x=i
    for _ in range(8): x=(x>>1)^(0xD8018001 if x&1 else 0)
    e[i]=x
def ecc(D,maj,mi,mm,inc,dst):  # D: (n,2352) 12부터
    n=len(D); size=maj*mi; A=D[:,12:]
    for m in range(maj):
        idx=(m>>1)*mm+(m&1); a=np.zeros(n,np.uint8); c=np.zeros(n,np.uint8)
        for _ in range(mi):
            t=A[:,idx]; idx+=inc
            if idx>=size: idx-=size
            a^=t; c^=t; a=f[a]
        a=b[f[a]^c]; D[:,dst+m]=a; D[:,dst+m+maj]=a^c
def fix(D):
    x=np.zeros(len(D),np.uint32)
    for k in range(2064): x=(x>>8)^e[(x^D[:,k])&255]
    for k in range(4): D[:,2064+k]=(x>>(8*k))&255
    D[:,2068:2076]=0; h=D[:,12:16].copy()
    ecc(D,86,24,2,86,2076); ecc(D,52,43,86,88,2248); assert (h==D[:,12:16]).all()
def main(outdir,movies=True):
    o=disc.ORIG; F=np.fromfile(o,np.uint8).reshape(-1,2352); fh=open(o,'rb')
    T=F[16:20].copy(); fix(T); assert (T==F[16:20]).all(),'EDC/ECC 계산 불일치'
    U=F.copy(); touched=np.zeros(len(F),bool)
    pv=disc.sec(fh,16,1); a=struct.unpack('<I',pv[158:162])[0]; n=struct.unpack('<I',pv[166:170])[0]
    files={x[0]:(x[1],x[2],x[4]) for x in disc.walk(fh,a,n)}
    def put(lba,data):
        d=np.frombuffer(data+b'\0'*(-len(data)%2048),np.uint8).reshape(-1,2048); old=U[lba:lba+len(d),16:2064]; ch=(old!=d).any(1); U[lba:lba+len(d),16:2064]=d; touched[lba:lba+len(d)]|=ch
    d2=bytearray(D)
    for p in glob.glob(W+'out/*.bin')+glob.glob(W+'out/conte/*.bin'):
        i=int(os.path.basename(p)[:-4]); q=open(p,'rb').read(); assert len(q)==len(raw(i)),p; s=ent[i][0]*2048; d2[s:s+len(q)]=q
    put(files['2'][0],bytes(d2))
    root=bytearray(disc.sec(fh,a,(n+2047)//2048)); chg=0
    for p in sorted(glob.glob(W+'out/mov/*.CAK')) if movies else []:
        nm=os.path.basename(p); q=open(p,'rb').read(); lba,sz,ro=files[nm]
        assert len(q)<=((sz+2047)//2048)*2048,('용량 초과',nm,len(q)-sz)
        put(lba,q); struct.pack_into('<I',root,ro+10,len(q)); struct.pack_into('>I',root,ro+14,len(q)); chg+=1
    put(a,bytes(root))
    k=np.where(touched)[0]
    for s in range(0,len(k),20000): q=U[k[s:s+20000]]; fix(q); U[k[s:s+20000]]=q
    os.makedirs(outdir,exist_ok=True); U.tofile(f'{outdir}/{NAME} (Track 1).bin')
    t2=glob.glob(W+'../rom/*(Japan) (Track 2).bin')[0]; shutil.copyfile(t2,f'{outdir}/{NAME} (Track 2).bin')
    cu=open(glob.glob(W+'../rom/*(Japan).cue')[0]).read().replace(os.path.basename(t2)[:-len(' (Track 2).bin')],NAME); assert NAME in cu
    cn='kr.cue' if outdir.rstrip('/').endswith('kr') else NAME+'.cue'; open(f'{outdir}/{cn}','w',newline='\r\n').write(cu)
    print('바뀐 섹터',len(k),'동영상',chg)
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else W+'kr')
