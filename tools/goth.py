# 부드러운 고딕 기울임(8배로 그려 축소) → 0~1 농도
import numpy as np; from PIL import Image,ImageDraw,ImageFont
K=8; _c={}
def fnt(name,size,wg):
    k=(name,size,wg)
    if k not in _c:
        if name=='noto': f=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',int(size*K)); f.set_variation_by_axes([wg])
        else: f=ImageFont.truetype('../'+name,int(size*K))
        _c[k]=f
    return _c[k]
def cover(t,size=13.5,name='noto',wg=600,slant=0.2,H=13,sx=1.0,sp=0.0,space=1.0):
    f=fnt(name,size,wg); a,b=f.getbbox('가뷁한')[1],f.getbbox('가뷁한')[3]
    xs=[];x=0
    for c in t: xs.append(x); x+=f.getlength(c)*(space if c==' ' else 1)+sp*K
    w=int(x)+K*8; h=b-a; im=Image.new('L',(w,h+K*4),0); d=ImageDraw.Draw(im)
    for c,x in zip(t,xs): d.text((x+K,-a),c,font=f,fill=255)
    im=im.transform((w+int(slant*h),im.height),Image.AFFINE,(1,slant,-slant*h,0,1,0),Image.BICUBIC)
    A=np.asarray(im,float)/255; X=np.where(A.any(0))[0]; A=A[:,X[0]:X[-1]+1]
    if sx!=1: A=np.asarray(Image.fromarray((A*255).astype(np.uint8)).resize((max(1,int(A.shape[1]*sx)),A.shape[0]),Image.LANCZOS),float)/255
    HH=-(-A.shape[0]//K); WW=-(-A.shape[1]//K); B=np.zeros((HH*K,WW*K)); B[:A.shape[0],:A.shape[1]]=A
    B=B.reshape(HH,K,WW,K).mean((1,3)); Y=np.where((B>.05).any(1))[0]; return B[:Y[-1]+1]
