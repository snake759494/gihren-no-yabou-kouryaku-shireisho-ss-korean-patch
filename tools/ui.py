# UI 스프라이트(272 텍스처, 273 정의) 한글화 → out/272.bin out/273.bin
import sys,os; sys.path.insert(0,'tools')
from spr import *; from tex import pal555; import kfont
r272=raw(272); P=pal555(r272[0x395bc:0x395bc+512])
SP=[list(s) for s in S]; GR=[list(g) for g in G]
def get(i):
    m,a,sz=S[i][:3]; w=(sz>>8)*8;h=sz&255
    if m&256: d=np.frombuffer(T[a*8:a*8+w*h//2],np.uint8); return np.stack([d>>4,d&15],1).ravel().reshape(h,w).copy()
    return np.frombuffer(T[a*8:a*8+w*h],np.uint8).reshape(h,w).copy()
def ital(t,n=14,bold=1,sl=4,sp=0):
    if sp:  # 좁은 칸: 띄어쓰기 3px, 그래도 넘치면 자간 -1
        ps=[]; x=0
        for c in t:
            if c==' ': x+=4; continue
            q=kfont.line(c,n).astype(bool); lead=0; ps.append((x,q)); x+=kfont.width(c,n)-(1 if sp>1 else 0)
        H0=max(q.shape[0] for _,q in ps); m=np.zeros((H0,x+4),bool)
        for a,q in ps: m[:q.shape[0],a:a+q.shape[1]]|=q
        m=m[:,:np.where(m.any(0))[0][-1]+1]
    else: m=kfont.line(t,n).astype(bool)
    if bold: b=np.zeros((m.shape[0],m.shape[1]+1),bool); b[:,:-1]|=m; b[:,1:]|=m; m=b
    ys=np.where(m.any(1))[0]; H=kfont.base(n)[1]-kfont.base(n)[0]; m=m[:H+2]
    if not m[H:].any(): m=m[:H]
    if sl:
        o=np.zeros((m.shape[0],m.shape[1]+sl),bool)
        for y in range(m.shape[0]):
            k=max(0,(H-1-y)//sl) if y<H else 0; k=min(k,sl); o[y,k:k+m.shape[1]]|=m[y]
        x=np.where(o.any(0))[0]; m=o[:,:x[-1]+1]
    return m
def paint(m,face,sh,soft=None,h=15,pad=0):
    H,W0=m.shape; w=(W0+2+7)//8*8; o=np.zeros((h,w),np.uint8)
    def put(dx,dy,c):
        for y,x in zip(*np.where(m)):
            if y+dy<h and x+dx<w: o[y+dy,x+dx]=c
    if soft is not None: put(2,1,soft); put(1,2,soft)
    put(1,1,sh); put(1,0,sh) if False else None; put(0,0,face); return o,W0+1
new={}  # 스프라이트번호 -> (픽셀,4비트?,x,y,mode)
import goth
_use=np.unique(np.concatenate([get(i).ravel() for i in list(range(44,48))+list(range(84,97))])); _use=_use[_use>0]
def aa(t,b4,maxw=999,h=15,bg=(57,57,82)):
    for size,space,sx in ((13.5,1,1),(13.5,.7,1),(13.2,.6,.97),(13,.6,.93),(13,.6,.89),(13,.5,.86)):
        c=goth.cover(t,size,'noto',560,space=space,sx=sx)
        if c.shape[1]+2<=maxw: break
    else: print('폭 초과',t,c.shape,maxw)
    H,W0=c.shape; w=(W0+2+7)//8*8; hh=max(h,H+2); im=np.zeros((hh,w,3))+bg; al=np.zeros((hh,w))
    for dy,dx,col,k in ((1,1,16,.95),(2,2,40,.35),(0,0,255,1.08)):
        m=(c*k).clip(0,1); R0=im[dy:dy+H,dx:dx+W0]; R0[:]=R0*(1-m[...,None])+col*m[...,None]; al[dy:dy+H,dx:dx+W0]=np.maximum(al[dy:dy+H,dx:dx+W0],m)
    if b4: q=(im.mean(2)/17).round().clip(1,15).astype(np.uint8)
    else:
        pal=P[_use].astype(float); q=_use[((im[:,:,None,:]-pal)**2).sum(3).argmin(2)].astype(np.uint8)
    q[al<.13]=0; q=q[:h]
    return q,W0+1
def center(i,t,cx,y,maxw,b4=0,h=15):
    o,w=aa(t,b4,maxw,h); new[i]=(o,b4,int(round(cx-w/2)),y,256 if b4 else 0)
TT={84:'제3세력 등장',85:'공국의 낙일',86:'연방군의 위협',87:'다가오는 지온',88:'오데사의 격전',89:'솔로몬 공략전',90:'우주요새 아 바오아 쿠',91:'오데사 방위전',92:'자브로에 지다',93:'진격하는 지온',94:'연방의 힘',95:'풀려난 봉인',96:'새로운 힘',97:'우주로',98:'하늘과 땅과'}
MV=['공통 오프닝','연방군 모드 오프닝','V작전 발동','V작전 종료','사이드7 조우전 보고','화이트베이스의 실전 보고','오데사 작전 개시','오데사 점령(연방판)','성1호 작전의 개시','아 바오아 쿠 공략전의 개시','아 바오아 쿠 점령','지온 본토 결전','솔라 시스템 조사','티탄즈 결성 선언','지온군 모드 오프닝','지구침공작전의 발동','오데사 점령(지온판)','지구침공작전의 초기목적 달성','사이드7 조우전 보고','화이트베이스대와의 교전 보고','자브로 상륙작전의 개시','루나 투 공략작전 제안','자브로 강하작전의 개시','솔라 레이 조사','제2차 브리티시 작전','가르마 자비의 국장','사기 고양 연설','정통 지온 설립 선언','네오 지온 결성 선언']
GL={309:'표지',310:'기동 데모',311:'RX 계획',312:'애너하임 일렉트로닉스사',313:'아 바오아 쿠',314:'아르테이시아 솜 다이쿤',315:'암초 공역',316:'일주일 전쟁',317:'에이스 파일럿',318:'EXAM 시스템',320:'오데사',321:'캐스발 렘 다이쿤',322:'캘리포니아 베이스',323:'그라나다',324:'그레이트 데긴',325:'겔도르바 조준',326:'콜로니 낙하',327:'사이클롭스대',328:'사이코뮤',329:'사이드3',331:'사이드5',333:'사이드6',335:'사이드7',337:'사하린가',338:'자브로',339:'스페이스노이드',340:'즘시티',341:'솔라 시스템',342:'솔라 레이',344:'솔로몬',345:'제13독립부대',346:'항아리',347:'티탄즈',348:'뾰족모자',349:'남극조약',350:'뉴타입',351:'빔 교란막',352:'V작전',353:'플라나간 기관',354:'브리티시 작전',355:'프로토 시리즈',356:'벨파스트 기지',357:'성1호 작전',358:'마그넷 코팅',359:'우성인류생존설',360:'루움 전역',361:'루나 투',362:'루비콘 계획'}
assert len(MV)==29
for i,t in TT.items():
    if S[i][0]&256:
        o,w=aa(t,1,144); new[i]=(o,1,int(round(72-w/2)),1,256)
    else: center(i,t,72,1,144,b4=1)
for k,t in enumerate(MV): center(145+k,t,100,1,198,b4=1)
for i,t in GL.items(): center(i,t,100,1,196,b4=1)
for i,t in {44:'용어해설',45:'메이킹 그림 콘티집',46:'명장면 애니메이션 갤러리',47:'스페셜 세이브 데이터'}.items():
    center(i,t,(S[i][3]+S[i][5]+1)/2,S[i][4],244)
# 사용처가 같은 그림을 쓰는 다른 스프라이트(제목 상자)도 함께 바꿈
base={44:'용어해설',45:'메이킹 그림 콘티집',46:'명장면 애니메이션 갤러리',47:'스페셜 세이브 데이터'}
for j,s in enumerate(S):
    for i,t in base.items():
        if j!=i and s[1:3]==S[i][1:3]: center(j,t,(s[3]+s[5]+1)/2,s[4],238); new[j]=new[j][:4]+(s[0],)
for g in (118,128,129,130,131,137): GR[g][0]=1
drop=set()
for g in (118,128,129,130,131,137): drop.add(G[g][1]+1)
# 세력 꼬리표: 녹색, 외곽선
for i,t in {174:'[지구연방군]',175:'[지온공국군]',176:'[네오 지온군]',177:'[정통 지온군]',178:'[티탄즈]'}.items():
    m=ital(t,11,0,0); w0=m.shape[1]+2; o=np.zeros((13,(w0+7)//8*8),np.uint8)
    for dy in range(3):
        for dx in range(3):
            yy,xx=np.where(m); k=yy+dy<13; o[yy[k]+dy,xx[k]+dx]=16
    yy,xx=np.where(m); k=yy+1<13; o[yy[k]+1,xx[k]+1]=217
    new[i]=(o,0,S[i][3],S[i][4],0)
# 안내창
def multi(i,ls,y0):
    ms=[aa(t,0,184)[0] for t in ls]; w=max(m.shape[1] for m in ms); o=np.zeros((16*len(ls),w),np.uint8)
    for k,m in enumerate(ms): o[16*k:16*k+15,:m.shape[1]]=m
    if w>184: print('안내창 폭',i,w)
    new[i]=(o,0,max(71,min(S[i][3],250-w)),y0,0)
for i in (1043,1054): multi(i,['기록을 정상적으로','저장하지 못했습니다.','다시 한번 시도하십시오.'],13)
multi(1067,['시스템 데이터 영역에','데이터를 저장하고 있습니다.'],20)
multi(1078,['데이터를 저장하고 있습니다.'],29); drop.add(1079); GR[175][0]-=1
# RAM 선택 막대
for i,t in {52:'본체 RAM',54:'카트리지 RAM'}.items():
    d=get(i); src=get(52); 
    for y in range(15): v=[int(q) for q in src[y,1:9] ]; d[y,8:104]=np.resize(src[y,0:8],96); d[y,96:]=src[y,96:]
    m=ital(t,11,0,0)[:13]; H,W1=m.shape
    for c,ofs in ((181,[(a,b) for a in(-1,0,1) for b in(-1,0,1)]),(16,[(0,0)])):
        for a,b in ofs:
            yy,xx=np.where(m); yy=yy+1+a; xx=xx+13+b; k=(yy>=0)&(yy<15)&(xx<112); d[yy[k],xx[k]]=c
    new[i]=(d,0,S[i][3],S[i][4],S[i][0])
# 세이브 설명
F3,FE,ZE='제3세력','연방군','지온군'
D={157:(F3,'제3세력인 네오 지온, 티탄즈, 정통 지온의 3가지 모드를 고를 수 있게 되는 데이터입니다.//「기렌의 야망」의 「NEW GAME」에서 시작합니다.',None),
158:(FE,'오데사에서의 격전과 화이트베이스대의 활약을 재현한 데이터입니다.','오데사'),
159:(FE,'우주요새 솔로몬을 둘러싼 연방과 지온의 싸움을 재현한 데이터입니다.','솔로몬'),
160:(FE,'아 바오아 쿠 요새를 둘러싼 1년전쟁 최후의 싸움을 재현한 데이터입니다.','아 바오아 쿠'),
161:(ZE,'지온군 측의 시점에서 오데사 작전을 재현한 데이터입니다.','마드라스'),
162:(ZE,'자브로 기습작전을 재현한 데이터입니다.//자브로 공략작전은 5턴 뒤에 소멸합니다.','오데사, 뉴욕/마드라스, 하와이'),
163:(ZE,'지온공국이 기울기 시작한 UC0079년 종반을 재현한 상급자용 데이터입니다.','자브로, 벨파스트,/트링턴, 루나 투를/제외한 모든 적 거점'),
164:(FE,'아군 본거지가 자브로뿐인 상태에서 시작하는 상급자용 하드 모드 데이터입니다.','모든 적 거점'),
165:(ZE,'아군 본거지가 즘시티뿐인 상태에서 시작하는 상급자용 하드 모드 데이터입니다.','모든 적 거점'),
166:(FE,'RX 시리즈 회수계획부터 시작하는 보너스 데이터. 통상 개발 가능한 모든 병기를 생산할 수 있습니다.',None),
167:(ZE,'제1차 강하작전 시점에서 통상 개발 가능한 모든 병기를 생산할 수 있는 보너스 데이터입니다.',None),
168:(FE,'통상 모드에서는 쓸 수 없는 특수한 유닛과 캐릭터를 사용할 수 있는 보너스 데이터입니다.',None),
169:(ZE,'통상 모드에서는 쓸 수 없는 특수한 유닛과 캐릭터를 사용할 수 있는 보너스 데이터입니다.',None),
170:(FE,'지구와 우주 사이에서 펼쳐지는 연방군과 지온군의 총력전을 상정한 특별편 데이터입니다.',''),
171:(ZE,'지구와 우주 사이에서 펼쳐지는 연방군과 지온군의 총력전을 상정한 특별편 데이터입니다.','')}
NEWG={}
def small(t): return paint(ital(t,11,0,0),15,2,None,14 if False else 13)[0]
for g,(f,txt,bs) in D.items():
    n,s=G[g]; keep=[]; txtslots=[]
    for i in range(s,s+n):
        t=(S[i][0]&256) and not (S[i][0]&2) and S[i][1] not in (0x5984,0x5990)
        if t and bs=='' and S[i][4]>=106: t=False   # ？？？
        (txtslots if t else keep).append(i)
    L=[(f,40,2)]; y=36; limit=88 if bs is not None else 146
    ps=txt.split('//')
    for p in ps:
        ls=kfont.wrap(' '+p if False else p,11,136); 
        # 첫 줄 들여쓰기
        ls=kfont.wrap("\u3000"+p,11,142) if True else ls
        for t in ls:
            ind=t.startswith('\u3000'); t=t.strip('\u3000 ')
            L.append((t,12 if ind else 0,y)); y+=14
    if y-14+12>90 and bs is not None: print('설명 넘침',g,len(L)-1,[l[0] for l in L])
    if bs:
        for k,t in enumerate(bs.split('/')): L.append((t,4,min(S[i][4] for i in txtslots if S[i][4]>=106)+14*k))
    if len(L)>len(txtslots): print('슬롯 부족',g)
    order=[SP[i][:] for i in keep]; slots=list(range(s,s+n))
    NEWG[g]=(order,L)
    for i in slots: drop.add(i)
    for k,o in enumerate(order): SP[s+k]=o; drop.discard(s+k)
    for k,(t,x,yy) in enumerate(L): new[s+len(order)+k]=(small(t),1,x,yy,256); drop.discard(s+len(order)+k)
    GR[g][0]=len(order)+len(L)
# 라벨(세력/난도, 즉시 진입)
def label(img,ts,x0,x1,n=11,ybase=(2,18)):
    o=img.copy()
    return o
lab={}
def relabel(i,items):
    d=get(i); 
    for t,x0,y0,x1,y1,tx,ty in items:
        reg=d[y0:y1,x0:x1]; v,c=np.unique(reg,return_counts=True); bg=int(v[c.argmax()]); d[y0:y1,x0:x1]=bg
        o,_=paint(ital(t,11,0,0),15,16,None,13); hh=min(13,y1-ty); 
        sub=d[ty:ty+hh,tx:tx+o.shape[1]]; k=o[:hh,:sub.shape[1]]>0; sub[k]=o[:hh,:sub.shape[1]][k]
    return d

for j,sj in enumerate(S):
    if j in drop or j in new: pass
def lab2(d,ts,H):  # 테두리 안쪽(1..30,1..13)을 비우고 글자
    for y0,t in ts:
        d[y0+1:y0+14,1:-1]=1; 
        if y0+14<H: d[y0+14,1:-1]=1
        m=ital(t,11,0,0); o,w=paint(m,15,16,None,13); x=max(3,(d.shape[1]-w)//2) if d.shape[1]<40 else 4
        o=o[:,:w]; k=o>0; d[y0+2:y0+15,x:x+w][k]=o[k]
    return d
LB={S[363][1:3]:lab2(get(363),[(0,'세력')],16),S[368][1:3]:lab2(get(368),[(0,'난도')],16),
    S[421][1:3]:lab2(get(421),[(0,'세력'),(16,'난도')],32),S[413][1:3]:lab2(get(413),[(0,'즉시 진입 가능지')],16)}
def build():
    tex=bytearray(T); R2=bytearray(R)
    live=[i for g,(n,s) in enumerate(GR) for i in range(s,s+n)]; live=set(live)
    keep=set(); used=np.zeros(len(T)//8,bool); ref=np.zeros(len(T)//8,bool)
    def rng(sp):
        w=(sp[2]>>8)*8;h=sp[2]&255; nb=w*h//2 if sp[0]&256 else w*h; return sp[1],sp[1]+(nb+7)//8
    for s in S: a,b=rng(s); ref[a:b]=1
    for i in range(1080):
        if i in new or i in drop: continue
        a,b=rng(SP[i]); used[a:b]=1
    free=ref&~used; cache={}
    def alloc(n):
        c=0
        for k in range(len(free)):
            c=c+1 if free[k] else 0
            if c==n: free[k-n+1:k+1]=0; return k-n+1
        raise SystemExit('텍스처 공간 부족 %d'%n)
    for i,(o,b4,x,y,md) in sorted(new.items(),key=lambda t:-t[1][0].size):
        h,w=o.shape; d=o.astype(np.uint8); raw_=((d[:,::2]<<4)|d[:,1::2]).tobytes() if b4 else d.tobytes()
        k=(b4,o.shape,raw_)
        if k not in cache:
            a=alloc((len(raw_)+7)//8); tex[a*8:a*8+len(raw_)]=raw_; cache[k]=a
        SP[i]=[md,cache[k],(w//8)<<8|h,x,y,x+w-1,y,x+w-1,y+h-1,x,y+h-1]
    for (a,sz),d in LB.items(): tex[a*8:a*8+d.size]=d.astype(np.uint8).tobytes()
    for g,(n,s) in enumerate(GR): R2[0x18+4*g:0x1c+4*g]=struct.pack('>2H',n,s)
    for i,s in enumerate(SP): R2[0x2d8+22*i:0x2d8+22*i+22]=struct.pack('>3H8h',*s)
    r2=bytearray(r272); r2[8:8+len(T)]=tex
    return bytes(r2),bytes(R2),int(free.sum())*8
if __name__=='__main__':
    a,b,f=build(); os.makedirs(W+'out',exist_ok=True); open(W+'out/272.bin','wb').write(a); open(W+'out/273.bin','wb').write(b); print('남은 텍스처',f)
