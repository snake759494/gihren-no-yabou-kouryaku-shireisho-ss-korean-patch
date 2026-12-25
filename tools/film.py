import struct,sys,glob,os
W=__import__('os').getcwd().replace(chr(92),'/')+'/'
def load(p):
    d=open(p,'rb').read(); hl=struct.unpack('>I',d[4:8])[0]
    f=d[16:48]; assert f[:4]==b'FDSC'
    info=dict(hlen=hl,ver=d[8:16],codec=f[8:12],h=struct.unpack('>I',f[12:16])[0],w=struct.unpack('>I',f[16:20])[0],bpp=f[20],ch=f[21],bits=f[22],comp=f[23],rate=struct.unpack('>H',f[24:26])[0],raw=f[8:])
    s=d[48:64]; base,n=struct.unpack('>2I',s[8:16]); info['base']=base
    S=[struct.unpack('>4I',d[64+16*i:80+16*i]) for i in range(n)]
    return d,info,S
if __name__=='__main__':
    for p in sorted(glob.glob(W+'fs/MOVIE*')):
        d,i,S=load(p); v=[s for s in S if s[2]!=0xffffffff]; a=[s for s in S if s[2]==0xffffffff]
        T=(v[-1][2]&0x7fffffff)+v[-1][3]; t=T/i['base']; fr=d[i['hlen']+v[1][0]:][:32]
        print(os.path.basename(p),i['w'],i['h'],i['ch'],i['bits'],i['rate'],i['base'],'v',len(v),'a',len(a),f'{t:.1f}s fps{len(v)/t:.1f} {len(d)/t/1024:.0f}KB/s key',sum(1 for s in v if not s[2]>>31),'maxv',max(s[1] for s in v),'avg',sum(s[1] for s in v)//len(v),'aud',a[1][1] if len(a)>1 else 0, fr[:10].hex(),d[24:48].hex() if p.endswith('001.CAK') else '')
