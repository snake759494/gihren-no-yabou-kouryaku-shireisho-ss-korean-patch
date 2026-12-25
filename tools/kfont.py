from PIL import Image,ImageDraw,ImageFont
import numpy as np
W=__import__('os').getcwd().replace(chr(92),'/')+'/'
SZ={7:8,9:10,11:12,14:21}
_f={}
def font(n):
    if n not in _f: _f[n]=ImageFont.truetype(W+f'fonts/Galmuri{n}.ttf',SZ[n])
    return _f[n]
def width(t,n): return int(round(font(n).getlength(t)))
def mask(t,n,sp=0):
    # 원래 픽셀 그대로(확대·축소 없음)인 1비트 글자
    f=font(n); w=width(t,n)+sp*len(t)+4; im=Image.new('1',(max(w,1),SZ[n]*2),0); d=ImageDraw.Draw(im); d.fontmode='1'
    if sp:
        x=0
        for c in t: d.text((x,0),c,font=f,fill=1); x+=width(c,n)+sp
    else: d.text((0,0),t,font=f,fill=1)
    return np.array(im)
_b={}
def base(n):
    if n not in _b:
        m=np.where(mask('가뷁한',n).any(1))[0]; _b[n]=(int(m[0]),int(m[-1])+1)
    return _b[n]
def line(t,n,sp=0):
    m=mask(t,n,sp); a,b=base(n); x=np.where(m.any(0))[0]
    return m[a:b+3,:(int(x[-1])+1 if len(x) else 1)]
def wrap(t,n,w):
    out=[]
    for p in t.split('/'):
        cur=''
        for wd in p.split(' '):
            c=(cur+' '+wd) if cur else wd
            if width(c,n)<=w: cur=c; continue
            if cur: out.append(cur)
            while width(wd,n)>w and len(wd)>1:
                k=len(wd)
                while k>1 and width(wd[:k],n)>w: k-=1
                out.append(wd[:k]); wd=wd[k:]
            cur=wd
        out.append(cur)
    return out
