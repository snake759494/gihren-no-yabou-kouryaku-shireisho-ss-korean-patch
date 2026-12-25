import sys; sys.path.insert(0,'tools')
from idx import *; import struct,numpy as np; from PIL import Image,ImageDraw; from tex import pal555
r=open(W+'out/272.bin','rb').read(); R=open(W+'out/273.bin','rb').read(); T=r[8:8+0x395b0]; P=pal555(r[0x395bc:0x395bc+512])
G=[struct.unpack('>2H',R[a:a+4]) for a in range(0x18,0x2d8,4)]; S=[struct.unpack('>3H8h',R[a:a+22]) for a in range(0x2d8,0x5fa8-21,22)]
def grp(g,W0,H0,ox=0,oy=0):
    c=np.full((H0,W0,3),(57,57,82),np.uint8); n,s=G[g]
    for i in range(s,s+n):
        m,a,sz=S[i][:3]; w=(sz>>8)*8;h=sz&255
        if w*h==0: continue
        if m&256: d=np.frombuffer(T[a*8:a*8+w*h//2],np.uint8); d=np.stack([d>>4,d&15],1).ravel().reshape(h,w); im=np.stack([d*17]*3,-1)
        else: d=np.frombuffer(T[a*8:a*8+w*h],np.uint8).reshape(h,w); im=P[d]
        x,y=S[i][3]+ox,S[i][4]+oy; w1,h1=S[i][7]-S[i][3]+1,S[i][8]-S[i][4]+1
        im=np.array(Image.fromarray(im.astype(np.uint8)).resize((w1,h1),0)); d=np.array(Image.fromarray(d.astype(np.uint8)).resize((w1,h1),0))
        for yy in range(h1):
            for xx in range(w1):
                if d[yy,xx] and 0<=y+yy<H0 and 0<=x+xx<W0: c[y+yy,x+xx]=im[yy,xx]
    return Image.fromarray(c)
im=Image.new('RGB',(1000,1200)); x=y=0
for g in list(range(25,40))+list(range(54,88))+list(range(109,157)):
    s=grp(g,200,17); im.paste(s,(x,y)); x+=202
    if x>900: x=0;y+=18
x=0; y+=20
im2=Image.new('RGB',(1000,560))
for k,g in enumerate(range(157,172)): im2.paste(grp(g,164,154,8),(k%6*166,k//6*156))
im2.paste(grp(172,256,80),(500,312)); im2.paste(grp(174,256,80),(500,394)); im2.paste(grp(175,256,80),(760,394)); im2.paste(grp(10,256,150,-90,-45),(760,312-0)); im2.paste(grp(12,130,20),(0,500))
im2.paste(grp(13,130,20),(0,530))
o=Image.new('RGB',(1000,y+560)); o.paste(im,(0,0)); o.paste(im2,(0,y)); o.resize((1600,int((y+560)*1.6)),0).save('png/uik.png')
