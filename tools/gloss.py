# 용어해설 46장 + 경고 3장 → out/{i}.bin
import sys,os; sys.path.insert(0,'tools')
from tex import *; import kfont,cv2
from PIL import Image
N=range(224,270); IM={i:image(raw(i),8) for i in N}; PL={i:palof(raw(i)) for i in N}
RGB={i:PL[i][IM[i]].astype(int) for i in N}
def photo(i):  # 사진(밝은 회색 테두리) 영역 = 글자가 아닌 255가 닿은 큰 덩어리
    m=(RGB[i].min(2)>150).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(m,connectivity=8); r=[]
    for k in range(1,n):
        x,y,w,h,a=st[k]
        if w>=50 and h>=40 and x<160: r.append((x,y,w,h))
    return r
TM={}; PH={}
for i in N:
    PH[i]=photo(i); m=IM[i]==255
    for x,y,w,h in PH[i]: m[max(0,y-3):y+h+3,max(0,x-3):x+w+3]=0
    TM[i]=m
def put(im,i,text,n,x,y,c=255):
    k=kfont.line(text,n).astype(bool); h,w=k.shape; h=min(h,224-y); w=min(w,352-x); im[y:y+h,x:x+w][k[:h,:w]]=c
def bgclean(i):
    im=IM[i].copy(); m=TM[i]; g=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0
    out=RGB[i].copy(); todo=m.copy(); 
    # 같은 배경을 쓰는 쪽
    sc=[]
    for j in N:
        if j==i: continue
        v=~m&~TM[j]; 
        for q in (i,j):
            for x,y,w,h in PH[q]: v[max(0,y-5):y+h+5,max(0,x-5):x+w+5]=0
        d=np.abs(RGB[i][v]-RGB[j][v]).mean(); sc.append((d,j))
    same=[j for d,j in sorted(sc) if d<6]
    for j in same:
        ok=todo&~TM[j]
        for x,y,w,h in PH[j]: ok[max(0,y-4):y+h+4,max(0,x-4):x+w+4]=0
        out[ok]=RGB[j][ok]; todo&=~ok
    if todo.any(): out=np.where(todo[...,None],cv2.inpaint(out.astype(np.uint8),todo.astype(np.uint8),3,cv2.INPAINT_TELEA),out)
    pal=PL[i].astype(int); q=im.copy(); yy,xx=np.where(m); d=((out[yy,xx][:,None]-pal[None])**2).sum(2); d[:,255]=10**9; q[yy,xx]=d.argmin(1); 
    return q,len(same),int(todo.sum())
def store(i,im):
    r=bytearray(raw(i)); L,px,pal,size,off=parse(bytes(r)); x0=min(t[3] for t in L); y0=min(t[4] for t in L)
    full=im
    for t in L:
        w=(t[2]>>8)*8;h=t[2]&255; o=off+t[1]*8; r[o:o+w*h]=full[t[4]-y0:t[4]-y0+h,t[3]-x0:t[3]-x0+w].tobytes()
    os.makedirs(W+'out',exist_ok=True); open(W+f'out/{i}.bin','wb').write(r)
def page(ln):
    i,tt,body,cap=ln.split('|'); i=int(i); im,ns,left=bgclean(i); m=TM[i]
    hd=m[:34, 158:].any(0); X=int(np.where(hd)[0][0])+158; ys=np.where(m[:,X:].any(1))[0]; Y=int(ys[0])
    small=i==264; n=11 if small else 14; step=13 if small else 16; right=338
    y=Y
    for t in tt.split('/'): put(im,i,t,n,X,y); y+=step
    y+=step; b2=kfont.wrap(body,n,right-X+2)
    if y+step*len(b2)>216: y-=step//2
    for t in b2: put(im,i,t,n,X,y); y+=step
    if y>220: print('세로 넘침',i,y,len(b2))
    if cap:
        cm=m.copy(); cm[:,X-4:]=0
        ph=PH[i]; bottom=max(b+h for a,b,w,h in ph)
        cy=np.where(cm.any(1))[0]; cx=np.where(cm.any(0))[0]
        ls=cap.split('/'); 
        # '왼쪽/' 같은 원문 빗금은 한 줄에 유지
        out=[]; k=0
        while k<len(ls):
            if ls[k].replace('<','') in ('왼쪽','오른쪽','왼쪽 위','오른쪽 위','왼쪽 아래','가운데') and k+1<len(ls): out.append(ls[k]+'/'+ls[k+1]); k+=2
            else: out.append(ls[k]); k+=1
        w=max(kfont.width(t,11) for t in out); x=int(cx[0]); lim=X-4 if i not in(237,268) else 300
        if x+w>lim: x=max(2,lim-w)
        if x+w>lim+4: print('설명 폭',i,x,w,lim)
        for k,t in enumerate(out): put(im,i,t,11,x+(6 if k else 0) if x+6+kfont.width(t,11)<=lim+2 else x,int(cy[0])+13*k)
        if int(cy[0])+13*len(out)>222: print('설명 세로',i)
    if i==257: # 사진 속 자막
        im=sub257(im)
    store(i,im); return i,im,ns,left
def sub257(im):
    q=im[78:97,23:143]; v,c=np.unique(q,return_counts=True); q[:]=v[c.argmax()]
    P=PL[257].astype(int); g=int(((P-190)**2).sum(1).argmin()); put(im,257,'사람은 변해 가요  우리처럼…',7,27,82,g); return im
def warn(i,ls):
    import goth
    r=raw(i); im=image(r,8); P=palof(r).astype(int); gi=(P[:,0]<20)&(P[:,1]>P[:,2]+10)&(P[:,1]>30); g=gi[im]; g[:,226:]=0; g[:50]=0
    if i==223: g[142:160,137:174]=0
    blk=int(P.sum(1).argmin()); im[g]=blk; ramp=[blk]+[k for k in range(256) if gi[k]]; col=np.array([P[k] for k in ramp])
    for t,x,y in ls:
        c=goth.cover(t,14.5,'noto',470,slant=0); h,w=c.shape
        q=np.array(ramp)[((c[...,None]*np.array([0,230,115])-0)[:,:,None,:]-col[None,None]).__pow__(2).sum(3).argmin(2)].astype(np.uint8)
        k=c>.1; R0=im[y:y+h,x:x+w]; 
        if P[R0].sum(2).max()>60: print('경고 화면 겹침',i,t)
        R0[k]=q[k]
    store(i,im); return Image.fromarray(palof(r)[im])
def title():
    # 로고 아래 작은 한글 자막(원본 로고는 그대로)
    r=np.frombuffer(raw(274),'>u2').copy(); a=r[:352*224].reshape(224,352)
    for t,n,y in (('기동전사 건담 기렌의 야망 공략지령서',11,130),):
        k=kfont.line(t,n).astype(bool); h,w=k.shape; x=(352-w)//2
        for dy in (-1,0,1):
            for dx in (-1,0,1): a[y+dy:y+dy+h,x+dx:x+dx+w][k]=0x8000|(1<<10|1<<5|1)
        a[y:y+h,x:x+w][k]=0xffff
    r[:352*224]=a.ravel(); open(W+'out/274.bin','wb').write(r.tobytes())
    Image.fromarray(pal555(a.astype('>u2').tobytes()).reshape(224,352,3)).save('png/tk.png')
if __name__=='__main__':
    res=[page(l.rstrip('\n')) for l in open('trans/gloss.txt',encoding='utf8') if l.strip()]
    print([(i,a,b) for i,_,a,b in res])
    title()
    A=[('세가새턴 본체의',2),('저장 데이터 관리 화면에서',3),('모든 기록을 지워 주십시오.',4),('(초기화해 주십시오.)',5)]
    y0=lambda k:61+17*k
    w1=warn(221,[('본체 RAM이 준비되어',26,y0(0)),('있지 않습니다.',26,y0(1))]+[(t,26,y0(k)) for t,k in A])
    w2=warn(222,[('백업 RAM이 준비되어',26,y0(0)),('있지 않습니다.',26,y0(1))]+[(t,26,y0(k)) for t,k in A])
    z=lambda k:58+17*k
    w3=warn(223,[('기록을 저장하기 위한 여유',29,z(0)),('용량이 모자라, 이대로 시작',29,z(1)),('해도 기록을 저장할 수',29,z(2)),('없습니다.',29,z(3)),('이 게임의 기록을',29,z(4)),('저장하려면',29,z(5)),('의',178,z(5)),('여유 용량이 필요합니다.',29,z(6))])
    S=Image.new('RGB',(1056,224)); [S.paste(w,(352*k,0)) for k,w in enumerate((w1,w2,w3))]; S.save('png/wk.png')
    for s in range(0,46,12):
        S=Image.new('RGB',(352*4,224*3))
        for k,(i,im,_,_) in enumerate(res[s:s+12]): S.paste(Image.fromarray(PL[i][im]),(k%4*352,k//4*224))
        S.save(f'png/gk{s//12}.png')
