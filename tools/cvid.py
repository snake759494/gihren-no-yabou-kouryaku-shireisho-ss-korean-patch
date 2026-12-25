# Cinepak 아래 스트립(100~199행)에 자막을 새기는 변환기
import struct,sys; sys.path.insert(0,'tools')
import numpy as np
BW=88
def chunks(fr,o,e):
    r=[]
    while o+4<=e:
        t,l=struct.unpack_from('>2H',fr,o); 
        if l<4 or o+l>e: break
        r.append((t,fr[o+4:o+l])); o+=l
    return r
def cbupd(cb,t,b):  # 갱신한 항목 집합
    sel=t&0x100; mono=t&0x400; n=4 if mono else 6; o=0; s=set()
    if not sel:
        k=min(256,len(b)//n); a=np.frombuffer(b[:k*n],np.uint8).reshape(k,n); cb[:k,:n]=a
        if mono: cb[:k,4:]=0
        return set(range(k))
    i=0
    while i<256 and o+4<=len(b):
        f=struct.unpack_from('>I',b,o)[0]; o+=4
        for j in range(32):
            if f>>(31-j)&1:
                if o+n>len(b): return s
                cb[i+j,:n]=np.frombuffer(b[o:o+n],np.uint8); 
                if mono: cb[i+j,4:]=0
                o+=n; s.add(i+j)
        i+=32
    return s
def vecs(t,b,N):  # [(블록,None|v1번호|(4개))]
    out=[None]*N; o=0; ln=len(b)
    if t&0x200:
        for i in range(min(N,ln)): out[i]=b[i]
        return out
    inter=t&0x100; m=0; f=0
    for i in range(N):
        if inter:
            m>>=1
            if not m:
                if o+4>ln: break
                f=struct.unpack_from('>I',b,o)[0]; o+=4; m=0x80000000
            if not f&m: continue
        m>>=1
        if not m:
            if o+4>ln: break
            f=struct.unpack_from('>I',b,o)[0]; o+=4; m=0x80000000
        if f&m: out[i]=(b[o],b[o+1],b[o+2],b[o+3]); o+=4
        else: out[i]=b[o]; o+=1
    return out
def wvecs(v,inter):
    out=bytearray(); m=0; pos=0; f=0
    def bit(x):
        nonlocal m,pos,f
        m>>=1
        if not m:
            pos=len(out); out.extend(b'\0\0\0\0'); m=0x80000000; f=0
        if x: f|=m; struct.pack_into('>I',out,pos,f)
    for q in v:
        if inter:
            bit(q is not None)
            if q is None: continue
        elif q is None: raise ValueError('키 프레임에 빈 블록')
        if isinstance(q,tuple): bit(1); out+=bytes(q)
        else: bit(0); out.append(q)
    return bytes(out)
def wsel(cb,idx):
    o=bytearray(); top=max(idx)//32+1
    for g in range(top):
        f=0; b=bytearray()
        for j in range(32):
            if g*32+j in idx: f|=1<<(31-j); b+=cb[g*32+j].tobytes()
        o+=struct.pack('>I',f)+b
    return bytes(o)
def chunk(t,b):
    b=b+b'\0'*(-len(b)%4) if t&0xf000==0x3000 or True else b
    return struct.pack('>2H',t,len(b)+4)+b
class Dec:
    def __init__(s,rows): s.v4=np.zeros((256,6),np.uint8); s.v1=np.zeros((256,6),np.uint8); s.N=rows*BW; s.px=np.zeros((s.N,4,6),np.uint8)
    def strip(s,fr,o,l):
        up4=set();up1=set();v=None;vt=0; full4=full1=False
        for t,b in chunks(fr,o+12,o+l):
            h=t>>8
            if h in(0x20,0x21,0x24,0x25): 
                up4|=cbupd(s.v4,t,b); full4|=not t&0x100
            elif h in(0x22,0x23,0x26,0x27): up1|=cbupd(s.v1,t,b); full1|=not t&0x100
            elif h in(0x30,0x31,0x32): vt=t; v=vecs(t,b,s.N)
        for i,q in enumerate(v or []):
            if q is None: continue
            if isinstance(q,tuple): s.px[i]=s.v4[list(q)]
            else:
                e=s.v1[q]; s.px[i,:,:4]=e[:4][:,None]; s.px[i,:,4:]=e[4:]
        return up4,up1,v,vt,full4,full1
def strips(fr):
    n=struct.unpack('>H',fr[8:10])[0]; o=12; r=[]
    for k in range(n):
        t,l,y0,x0,y1,x1=struct.unpack('>6H',fr[o:o+12]); r.append((t,o,l,y1-y0)); o+=l
    return r
def rgbof(px,rows):
    Y=px[:,:,:4].astype(int); U=px[:,:,4].astype(np.int8).astype(int); V=px[:,:,5].astype(np.int8).astype(int)
    im=np.zeros((rows*4,BW*4,3),np.uint8)
    yy=np.stack([Y+2*V[...,None],Y-(U[...,None]>>1)-V[...,None],Y+2*U[...,None]],-1).clip(0,255).astype(np.uint8)  # N,4,4,3
    a=yy.reshape(rows,BW,2,2,2,2,3).transpose(0,2,4,1,3,5,6).reshape(rows*4,BW*4,3); return a
# ---- 자막 ----
import kfont
def textmap(lines,n=14,bold=False):
    """아래 스트립(100행×352) 2×2 조각별: -1=그림, 0~15=흑백 무늬"""
    W=np.zeros((100,352),bool); p=18; y=100-6-p*len(lines)+2
    y&=~1
    for t in lines:
        k=kfont.line(t,n).astype(bool)
        if bold: b=np.zeros((k.shape[0],k.shape[1]+1),bool); b[:,:-1]|=k; b[:,1:]|=k; k=b
        h,w=k.shape
        if w>340: print('자막 폭 넘침',w,t)
        x=(352-w)//2; W[y:y+h,x:x+w]|=k; y+=p
    O=np.zeros_like(W); Q=np.pad(W,1)
    for dy in(0,1,2):
        for dx in(0,1,2): O|=Q[dy:dy+100,dx:dx+352]
    a=O.reshape(50,2,176,2).any((1,3)); w=W.reshape(50,2,176,2).transpose(0,2,1,3).reshape(50,176,4)
    m=(w*np.array([8,4,2,1])).sum(2); m[~a]=-1
    return m.reshape(25,2,BW,2).transpose(0,2,1,3).reshape(25*BW,4)  # 블록×4조각
PAT=np.array([[250 if (k>>(3-j))&1 else 8 for j in range(4)]+[0,0] for k in range(16)],np.uint8)
def near(cb,ban,tg):  # tg: (M,6) → 색인
    a=cb.astype(np.int32).copy(); a[:,4:]=cb[:,4:].astype(np.int8); t=tg.astype(np.int32).copy(); t[:,4:]=tg[:,4:].astype(np.int8)
    d=((t[:,None,:4]-a[None,:,:4])**2).sum(2)+3*((t[:,None,4:]-a[None,:,4:])**2).sum(2)
    if ban: d[:,list(ban)]=1<<30
    return d.argmin(1),d.min(1)
def convert(frames,subs):
    """frames: 원본 프레임 바이트, subs: [(시작프레임,끝프레임,줄들)] → 새 프레임들"""
    D=[Dec(25),Dec(25)]; E4=np.zeros((256,6),np.uint8); E1=np.zeros((256,6),np.uint8); out=[]
    # 자막 구간마다 가장 덜 쓰는 항목 16개
    ev=sorted(subs); cur=None; R=[]; dirty=False; prev=None; stale=set()
    use=[None]*len(ev); T=[textmap(l) for _,_,l in ev]
    d2=Dec(25); cnt=[np.zeros(256,int) for _ in ev]; d1=None
    for f,fr in enumerate(frames):
        k=next((k for k,e in enumerate(ev) if e[0]<=f<e[1]),None)
        if k is None: continue
        t,o,l,_=strips(fr)[1]
        for ct,b in chunks(fr,o+12,o+l):
            if ct>>8 in(0x30,0x31):
                for q in vecs(ct,b,2200):
                    if isinstance(q,tuple):
                        for z in q: cnt[k][z]+=1
    for k in range(len(ev)): use[k]=np.argsort(cnt[k],kind='stable')[:16].tolist()
    shown=np.full((2200,4),-1); 
    for f,fr in enumerate(frames):
        st=strips(fr); key=not fr[0]&1
        assert len(st)==2
        if key: base4,base1=None,None
        D[0].strip(fr,st[0][1],st[0][2])
        if key: D[1].v4[:]=D[0].v4; D[1].v1[:]=D[0].v1
        t,o,l,h=st[1]; up4,up1,v,vt,f4,f1=D[1].strip(fr,o,l)
        k=next((k for k,e in enumerate(ev) if e[0]<=f<e[1]),None)
        want=T[k] if k is not None else np.full((2200,4),-1)
        if k is None and (shown<0).all() and not dirty: 
            E4[:]=D[1].v4; E1[:]=D[1].v1; out.append(fr); continue
        r=use[k] if k is not None else []
        N4=D[1].v4.copy()
        if r: N4[r]=PAT
        if key: need=set(range(256)); need1=set(up1)
        else:
            need={i for i in range(256) if (N4[i]!=E4[i]).any()}; need1=set(up1)
        E4[:]=N4; ban=set(r); dirty=False
        # 벡터
        nv=[None]*2200 if v is None else list(v)
        chg=(want!=shown).any(1); txt=(want>=0)
        rev={p:r[p] for p in range(16)} if r else {}
        fix=[]  # (블록,조각)
        for i in range(2200):
            q=nv[i]; w=want[i]; hasT=txt[i].any()
            if hasT:
                full=txt[i].all()
                if not key and not chg[i] and (q is None or full): nv[i]=None; continue
                fix.append(i)
            elif chg[i] and q is None: fix.append(i)     # 자막이 걷힌 자리의 그림 복구
            elif isinstance(q,tuple) and ban and any(z in ban for z in q): fix.append(i)
        if fix:
            tg=D[1].px[fix].reshape(-1,6); n4,e4=near(E4,ban,tg); n4=n4.reshape(-1,4); e4=e4.reshape(-1,4)
            for j,i in enumerate(fix):
                q=nv[i]; c=list(n4[j])
                if isinstance(q,tuple): c=[z if z not in ban else c[a] for a,z in enumerate(q)]
                for a in range(4):
                    if want[i][a]>=0: c[a]=rev[int(want[i][a])]
                nv[i]=tuple(int(z) for z in c)
            # 그림 복구 블록은 V1이 더 낫다면 V1
            pure=[(j,i) for j,i in enumerate(fix) if not txt[i].any() and not isinstance(nv[i],int) and v[i] is None] if v is not None else []
            if pure:
                P=D[1].px[[i for _,i in pure]].astype(np.int32); C=D[1].v1.astype(np.int32).copy(); C[:,4:]=D[1].v1[:,4:].astype(np.int8); uv=P[:,:,4:].astype(np.uint8).astype(np.int8).astype(np.int32)
                dd=np.zeros((len(pure),256))
                for a in range(4): dd+=((P[:,a,None,:4]-C[None,:,a,None])**2).sum(2)+3*((uv[:,a,None]-C[None,:,4:])**2).sum(2)
                b=dd.argmin(1)
                for z,(j,i) in enumerate(pure):
                    if dd[z,b[z]]<=e4[j].sum()*1.02: nv[i]=int(b[z])
        shown=want.copy()
        body=b''
        if need: body+=chunk(0x2000,N4.tobytes()) if len(need)>250 else chunk(0x2100,wsel(N4,need))
        if need1: body+=chunk(0x2200,D[1].v1[:max(need1)+1].tobytes()) if f1 else chunk(0x2300,wsel(D[1].v1,need1))
        if key: body+=chunk(0x3000,wvecs(nv,False))
        else: body+=chunk(0x3100,wvecs(nv,True))
        s2=struct.pack('>6H',t,len(body)+12,*struct.unpack('>4H',fr[o+4:o+12]))+body
        n=fr[:o]+s2; n+=b'\0'*(-len(n)%4)
        # 원본 규칙: 머리글 길이 = 실제 크기 - 8
        n=bytes([fr[0]])+(len(n)-8).to_bytes(3,'big')+n[4:]
        out.append(n)
        # 자막이 끝난 뒤 원본 상태로 돌아왔는지
        dirty=k is not None
    return out
