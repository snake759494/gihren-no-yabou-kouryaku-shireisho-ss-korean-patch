import struct,sys
sys.path.insert(0,'tools')
from idx import raw,W
import numpy as np
from PIL import Image
def parse(r):
    typ,data,a,b,c,e=struct.unpack('>6I',r[:24])
    n=struct.unpack('>H',r[8+a:10+a])[0]
    L=[struct.unpack('>3H8h',r[0x1c+22*i:0x1c+22*i+22]) for i in range(n)]
    size=struct.unpack('>I',r[8+data:12+data])[0]; px=r[12+data:12+data+size]
    pal=r[8+c:8+data]
    return L,px,pal,size,12+data
def image(r,bpp,crop=True):
    L,px,pal,size,_=parse(r)
    xs=[v for t in L for v in t[3::2]]; ys=[v for t in L for v in t[4::2]]
    x0,y0=min(xs),min(ys); im=np.zeros((max(ys)-y0+1,max(xs)-x0+1),np.uint8); 
    for t in L:
        w=(t[2]>>8)*8; h=t[2]&255; o=t[1]*8
        d=np.frombuffer(px[o:o+w*h*bpp//8],np.uint8)
        if bpp==4: d=np.stack([d>>4,d&15],1).ravel()
        d=d.reshape(h,w); im[t[4]-y0:t[4]-y0+h,t[3]-x0:t[3]-x0+w]=d
    return im
def pal555(b):
    v=np.frombuffer(b,'>u2').astype(int); return np.stack([(v&31)*255//31,((v>>5)&31)*255//31,((v>>10)&31)*255//31],-1).astype(np.uint8)
def palof(r):
    L,px,pal,size,off=parse(r); o=off+size+4; return pal555(r[o:o+512])
