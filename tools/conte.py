# 콘티 페이지 한글화:  #번호 다음 줄마다  x0,y0,x1,y1[,옵션]|한글   옵션: 9/11/14=글자크기 c=가운데 k=지우지않음 e=지우기만 b=굵게 f=영역 전체 지움 u=위 정렬 v=세로쓰기 pN=줄간격
import sys,re,glob; sys.path.insert(0,'tools')
from seg import *; from kfont import *
TIMES=['2분 30초','1분 15초','50초','50초','40초','50초','40초','40초','40초','40초','40초','40초','30초','30초','1분 15초','40초','50초','50초','40초','50초','40초','40초','40초','30초','40초','25초','25초','30초','40초']
def spec():
    P={}; cur=None
    for f in sorted(glob.glob(W+'trans/conte*.txt')):
        for ln,l in enumerate(open(f,encoding='utf8'),1):
            l=l.rstrip('\n')
            if not l.strip() or l.startswith(';'): continue
            if l[0]=='#': cur=int(l[1:].split()[0]); P.setdefault(cur,[]); continue
            a,t=l.split('|',1); a=a.split(','); 
            try:
                c=[float(v) for v in a[:4]]
                if 'conte1.' not in f:
                    if cur%2: c[0]-=768; c[2]-=768
                    c=[round(v/2.4) for v in c]
                P[cur].append((*[int(v) for v in c],a[4:],t.strip()))
            except Exception: raise SystemExit(f'{f}:{ln}: {l}')
    return P
FX={201:(17,24,376),214:(17,24,377),220:(16,27,380)}; CUR=[0]
def frame(im):
    h,v=lines(im); xs=cols(im)
    if CUR[0] in FX: x,t,q=FX[CUR[0]]; return [x+o for o in(0,23,133,198,260,283)],[t,q]
    if len(xs)<4: return xs,[]
    r=(im[:,xs[0]:xs[-1]]<12).sum(1); r=r+np.roll(r,1)+np.roll(r,-1)
    sc=[r[t]+max(r[t+6:t+10]) for t in range(22,33)]; t=22+int(np.argmax(sc)); q=370+int(np.argmax(r[370:390]))
    return xs,([t,q] if r[t]>120 and r[q]>120 else [])
def erase(im,ref,box,full=False,keep=None):
    x0,y0,x1,y1=box; d=(ref<13)&~keep; lab,n=ni.label(d[max(0,y0-6):y1+6,max(0,x0-6):x1+6],np.ones((3,3))); oy,ox=max(0,y0-6),max(0,x0-6)
    er=np.zeros(im.shape,bool); s=ni.find_objects(lab)
    if n:
        tot=np.bincount(lab.ravel(),minlength=n+1); ins=np.bincount(lab[y0-oy:y1-oy,x0-ox:x1-ox].ravel(),minlength=n+1)
        # 영역 밖으로 이어지는 큰 획은 남긴다
        glab=lab; ok=ins/np.maximum(tot,1)>0.6; ok[0]=False
        er[oy:oy+lab.shape[0],ox:ox+lab.shape[1]]=ok[glab]
        if full: z=np.zeros_like(er); z[y0:y1,x0:x1]=1; er|=z&(ref<13)&~keep
    dl=ni.binary_dilation(er,np.ones((3,3)))&~keep; z=np.zeros_like(er); z[max(0,y0-3):y1+3,max(0,x0-3):x1+3]=1; dl=er|(dl&z&(ref>=11))
    im[dl]=14; return er
def put(im,x,y,t,n,bold=False,col=1):
    m=line(t,n); 
    if bold: m=np.pad(m,((0,0),(0,1)))|np.pad(m,((0,0),(1,0)))
    h,w=m.shape; ys,xs=np.where(m); ys+=y; xs+=x; k=(ys>=0)&(ys<400)&(xs>=0)&(xs<320); im[ys[k],xs[k]]=col
def common(im,ref,keep,xs,ys):
    if len(xs)<5 or not ys: return
    X=[xs[0]]+[min(xs,key=lambda v:abs(v-(xs[0]+o))) for o in(23,133,198,260,283)]
    X=[xs[0]+o if abs(v-(xs[0]+o))>8 else v for v,o in zip(X,(0,23,133,198,260,283))]
    top=min(ys); bot=max(ys)
    for a,b,t in zip(X,X[1:],('컷','그림','내용','대사','초')):
        if t=='그림' : a,b=a,b
        erase(im,ref,(a+2,top+1,b-1,top+9),True,keep); w=width(t,7); put(im,(a+b-w)//2+1,top+1,t,7)
    erase(im,ref,(X[4]-22,top-11,X[5]+6,top-1),True,keep); put(im,X[5]-width('(주)선라이즈',7)+2,top-10,'(주)선라이즈',7)
    if bot-top>300: erase(im,ref,(X[0]-1,bot+2,X[0]+34,bot+10),True,keep); put(im,X[0]+1,bot+2,'재생지 사용',7)
PART=set('은 는 을 를 의 에 가 로 으로 와 과 도 만 에서 에서도 에게 에게서 까지 부터 인 라는 이라는 이라고 이라 라고 이다 이라니 이다…… 입니다 투로 들 기를'.split())
VERB=('되어','되는','되었','된다','되고','됩니','하는','하고','하기','하여','한다','했다','당하','하지','합니')
FRAG=('슈츠','노이드','베이스','니다','습니','됩니','들에','들은','들이','이었','터인','트먼','아쿠','크래프트')
def join(t):
    P=t.split('/'); o=P[0]
    for a in P[1:]:
        w=(a.split(' ')+[''])[0]; k=w.strip('.,!?」()…'); pv=o[-1:] 
        ok=bool(re.match('[가-힣A-Z0-9]',pv)) and (k in PART or a.startswith(FRAG) or (a.startswith(VERB) and pv not in '이가은는을를도게히로서면고 '))
        o+=('' if ok else '\n')+a
    return o
def table15(im):
    T=['공통 오프닝','연방군 모드 오프닝','V작전 발동','V작전 종료','사이드7 조우전 보고','화이트베이스의 실전 보고','오데사 작전 개시','오데사 점령(연방판)','성1호 작전의 개시','아 바오아 쿠 공략전의 개시','아 바오아 쿠 점령','지온 본토 결전','솔라 시스템 조사','티탄즈 결성 선언','지온군 모드 오프닝','지구침공작전의 발동','오데사 점령(지온판)','지구침공작전의 초기목적 달성','사이드7 조우전 보고','화이트베이스대와의 교전 보고','자브로 상륙작전의 개시','루나 투 공략작전 제안','자브로 강하작전의 개시','솔라 레이 조사','제2차 브리티시 작전','가르마 자비의 국장','사기 고양 연설','정통 지온 설립 선언','네오 지온 결성 선언']
    S=TIMES
    im[24:246,34:210]=14; put(im,40,28,'무비 종류',9); im[40,36:86]=3
    X=(50,72,212,262); y0=48; p=11
    for k in range(31): im[y0+k*p,X[0]:X[3]+1]=4
    for x in X: im[y0:y0+30*p+1,x]=2
    put(im,X[1]+45,y0+2,'무비 타이틀',7); put(im,X[2]+17,y0+2,'시간',7)
    for k,(t,s) in enumerate(zip(T,S)):
        y=y0+(k+1)*p+2; put(im,X[1]-6-width(str(k+1),7),y,str(k+1),7); put(im,X[1]+5,y,t,7); put(im,X[3]-5-width(s,7),y,s,7)
def render(i,items,warn=None):
    CUR[0]=i; ref=page(i); im=ref.copy()
    if i==15: table15(im); return im
    h,v=lines(ref); keep=h|v; xs,ys=frame(ref)
    if any(o[4]==['nohead'] for o in items): items=[o for o in items if o[4]!=['nohead']]
    else: common(im,ref,keep,xs,ys)
    for x0,y0,x1,y1,op,t in items:
        if 'k' not in op: erase(im,ref,(x0,y0,x1,y1),'s' not in op,keep&~np.array('L' in op))
    todo=[o for o in items if 'e' not in o[4] and o[5]]; todo.sort(key=lambda o:(0 if 'c' in o[4] or 'v' in o[4] else 1))
    placed=[]
    def ov(r,q): return max(0,min(r[2],q[2])-max(r[0],q[0]))*max(0,min(r[3],q[3])-max(r[1],q[1]))
    PT={7:9,9:11,11:14,14:17}
    for z,(x0,y0,x1,y1,op,t) in enumerate(todo):
        n0=next((int(o) for o in op if o in('7','9','11','14')),7)
        fixed=next((int(o[1:]) for o in op if re.fullmatch(r'p\d+',o)),0); ctr='c' in op or 'v' in op
        X1=x1
        if not ctr and 'w' not in op and xs and x0>xs[0]+120:
            r=[x for x in xs if x>x0+20]; X1=max(x1,min(r)-1) if r and min(r)<x1+30 else x1
        obs=placed+[(o[0]+1,o[1]+2,o[2]-1,o[3]-2) for o in todo[z+1:]]
        best=None
        for k,(n,flow) in enumerate(((n0,0),(n0,1),(n0,2),(9,1),(9,2),(7,0),(7,1),(7,2))):
            if n>n0: continue
            pt=fixed or PT[n]; tt='/'.join(join(q) for q in t.split('//')); tt=tt.replace('\n','/' if flow==0 else ' '); tt=tt.replace('/',' ') if flow==2 else tt; hard=tt.count('/')+1
            wds=[width(q,n) for q in re.split('[ /]+',tt) if len(q)>1] if 'v' not in op else []; mw=max(wds,default=0)
            RS={X1:0,x1:0}
            if mw>x1-x0: RS.update({min(318,x0+mw+1):min(20,(x0+mw+1-X1)*.6)} if 0<x0+mw+1-X1<34 else {})
            for R in sorted(RS,reverse=True):
                for off in ((0,) if ctr else (0,-3,-6,3)):
                    X=x0+off
                    if R-X<16 and off: continue
                    bk=RS[R]+26*sum(q>R-X for q in wds)*(y1-y0>=2*pt-3 or '/' in tt)
                    L=list(tt.replace(' ','')) if 'v' in op else ([tt] if y1-y0<2*pt-3 and '/' not in tt else wrap(tt,n,R-X)); H=len(L)*pt-(pt-base(n)[1]+base(n)[0]); wm=max(width(q,n) for q in L)
                    yb=y0 if H>=y1-y0 else y0+min((y1-y0-H)//2,6 if 'c' not in op else 999)
                    xx=X+(x1-x0-wm)//2 if ctr else X+min(0,318-X-wm)
                    m=4 if 'o' in op else 0
                    for dy in ((0,-1,1,-2,2) if ctr else range(-16,17)):
                        rc=(xx-m,yb+dy-m//2,xx+wm+m,yb+dy+H+m//2)
                        c=bk+k*7+(8 if len(L)>hard and flow==0 else 0)+abs(dy)*1.5+abs(off)+3*max(0,H-(y1-y0)-4)+8*sum(ov(rc,q)>0 for q in obs)+sum(ov(rc,q) for q in obs)*1.5+(400 if rc[3]>392 else 0)
                        if best is None or c<best[0]: best=(c,n,pt,L,H,X,yb+dy,rc)
        c,n,pitch,L,H,X,y,rc=best
        o=sum(ov(rc,q) for q in obs)
        if warn is not None and (o>25 or H>y1-y0+16): warn.append((i,x0,y0,x1,y1,H,'겹침',o,t))
        if 'o' in op or 'q' in op:
            wm=max(width(q,n) for q in L); cx=(x0+x1)//2; cy=(y0+y1)//2+y-(y0 if H>=y1-y0 else y0+(y1-y0-H)//2); a=max(wm//2+(6 if 'o' in op else 3),(x1-x0)//2); b=max(H//2+3,(y1-y0)//2)
            c8=im.copy(); (cv2.ellipse(c8,(cx,cy),(a,b),0,0,360,3,1) if 'o' in op else cv2.rectangle(c8,(cx-a,cy-b),(cx+a,cy+b),3,1)); im[:]=c8
        placed.append(rc)
        for s in L:
            x=X+((x1-x0-width(s,n))//2 if ctr else min(0,318-X-width(s,n))); put(im,x,y,s,n,'b' in op); y+=pitch
    return im
def big(im,S=2.4,tag=''):
    g=cv2.resize((im*17).astype(np.uint8),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC); return cv2.putText(g.copy(),tag,(340,25),0,.6,0,2)
if __name__=='__main__':
    P=spec(); a,b=int(sys.argv[1]),int(sys.argv[2]); w=[]; ims=[big(render(i,P.get(i,[]),w),1.6 if len(sys.argv)>3 else 2.4,f'#{i}') for i in range(a,b)]
    for q in w: print('넘침',q)
    n=3 if len(sys.argv)>3 else 2
    for k in range(0,len(ims),n): 
        c=ims[k:k+n]+[np.full_like(ims[0],255)]*(n-len(ims[k:k+n])); Image.fromarray(np.hstack(c)).save(W+f'png/r{a+k}.png')
