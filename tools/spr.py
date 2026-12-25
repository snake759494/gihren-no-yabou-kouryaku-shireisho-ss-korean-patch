import struct,sys
sys.path.insert(0,'tools')
from idx import raw,W
import numpy as np
from PIL import Image
R=raw(273); T=raw(272)[8:8+0x395b0]
G=[struct.unpack('>2H',R[a:a+4]) for a in range(0x18,0x2d8,4)]
S=[struct.unpack('>3H8h',R[a:a+22]) for a in range(0x2d8,0x5fa8-21,22)]
if __name__=='__main__':
    import collections
    print(len(G),len(S)); print(G); print(collections.Counter(s[0] for s in S))
    u={}
    for i,s in enumerate(S): u.setdefault((s[1],s[2]),[]).append(i)
    k=sorted(u); print(len(k))
    for a,b in zip(k,k[1:]+[(0x395b0//8,0)]):
        w=(a[1]>>8)*8;h=a[1]&255; gap=(b[0]-a[0])*8
        print(hex(a[0]),f'{w}x{h}',gap,round(gap*8/(w*h),2) if w*h else 0,'modes',{S[i][0] for i in u[a]},len(u[a]),u[a][:4], S[u[a][0]][3:])
