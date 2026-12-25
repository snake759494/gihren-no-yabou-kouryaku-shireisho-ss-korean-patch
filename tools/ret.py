# 창 없는 libretro 구동기 (새턴)
import ctypes as C,os,sys,numpy as np
from PIL import Image
W=__import__('os').getcwd().replace(chr(92),'/')+'/'
B=dict(b=0,y=1,select=2,start=3,up=4,down=5,left=6,right=7,a=8,x=9,l=10,r=11,l2=12,r2=13)
class GI(C.Structure): _fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]
class Var(C.Structure): _fields_=[('k',C.c_char_p),('v',C.c_char_p)]
class AV(C.Structure): _fields_=[('bw',C.c_uint),('bh',C.c_uint),('mw',C.c_uint),('mh',C.c_uint),('ar',C.c_float),('fps',C.c_double),('sr',C.c_double)]
class Emu:
    def __init__(s,cue,core='yabause',opts=None,log=False):
        s.d=C.CDLL(W+f'emu/core/{core}_libretro.dll'); d=s.d; s.keys=set(); s.img=None; s.fmt=0; s.snd=None; s.fc=0
        s.opts={k.encode():v.encode() for k,v in (opts or {}).items()}; s.seen={}; s.log=log
        s.sysd=(W+'emu/sys').encode(); s.savd=(W+'emu/save').encode()
        E=C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p); V=C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
        A=C.CFUNCTYPE(None,C.c_int16,C.c_int16); AB=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t); P=C.CFUNCTYPE(None); I=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
        L=C.CFUNCTYPE(None,C.c_int,C.c_char_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p)
        def lg(l,f,a,b,c_,e):
            if s.log: print('[core]',f.decode('utf8','replace').strip(),flush=True)
        s._l=L(lg)
        def env(c,p):
            c&=0xffff
            if c==9 or c==31: C.cast(p,C.POINTER(C.c_char_p))[0]=s.sysd if c==9 else s.savd; return True
            if c==10: s.fmt=C.cast(p,C.POINTER(C.c_int))[0]; return True
            if c==15:
                v=C.cast(p,C.POINTER(Var)); k=v[0].k
                if k in s.opts: v[0].v=s.opts[k]; return True
                return False
            if c==16:
                v=C.cast(p,C.POINTER(Var)); i=0
                while v[i].k: s.seen[v[i].k.decode()]=v[i].v.decode('utf8','replace'); i+=1
                return True
            if c==17: C.cast(p,C.POINTER(C.c_bool))[0]=False; return True
            if c==27: C.cast(p,C.POINTER(C.c_void_p))[0]=C.cast(s._l,C.c_void_p).value; return True
            if c==3: C.cast(p,C.POINTER(C.c_bool))[0]=True; return True
            return False
        def vid(p,w,h,pt):
            s.fc+=1
            if p: s.last=(C.string_at(p,pt*h),w,h,pt)
        def aud(p,n):
            if s.snd is not None: s.snd.append(C.string_at(p,n*4))
            return n
        s.cb=[E(env),V(vid),A(lambda l,r:None),AB(aud),P(lambda:None),I(lambda p,dv,ix,i:1 if p==0 and dv&255==1 and i in s.keys else 0)]
        s.last=None
        for f,c in zip(('environment','video_refresh','audio_sample','audio_sample_batch','input_poll','input_state'),s.cb): getattr(d,'retro_set_'+f)(c)
        d.retro_load_game.restype=C.c_bool; d.retro_serialize_size.restype=C.c_size_t
        d.retro_serialize.argtypes=d.retro_unserialize.argtypes=[C.c_void_p,C.c_size_t]; d.retro_serialize.restype=d.retro_unserialize.restype=C.c_bool
        d.retro_get_memory_data.restype=C.c_void_p; d.retro_get_memory_size.restype=C.c_size_t
        d.retro_init(); g=GI(cue.encode('utf-8'),None,0,None)
        if not d.retro_load_game(C.byref(g)): raise SystemExit('load fail')
        d.retro_get_system_av_info(C.byref(AV()))
        d.retro_set_controller_port_device(0,1)
    def run(s,n=1,keys=''):
        s.keys={B[k] for k in keys.split()} 
        for _ in range(n): s.d.retro_run()
        s.keys=set()
    def press(s,k,hold=4,after=20): s.run(hold,k); s.run(after)
    def shot(s,fn=None):
        b,w,h,pt=s.last
        if s.fmt==1: a=np.frombuffer(b,np.uint8).reshape(h,pt//4,4)[:,:w,2::-1]
        else:
            v=np.frombuffer(b,'<u2').reshape(h,pt//2)[:,:w]
            a=(np.stack([v>>11<<3,(v>>5&63)<<2,(v&31)<<3],-1) if s.fmt==2 else np.stack([(v>>10&31)<<3,(v>>5&31)<<3,(v&31)<<3],-1)).astype(np.uint8)
        im=Image.fromarray(a.copy())
        if fn: im.save(fn)
        return im
    def state(s):
        n=s.d.retro_serialize_size(); b=C.create_string_buffer(n); assert s.d.retro_serialize(b,n); return b.raw
    def load(s,b): assert s.d.retro_unserialize(b,len(b))
    def mem(s,i=2):
        n=s.d.retro_get_memory_size(i); p=s.d.retro_get_memory_data(i); return (C.c_uint8*n).from_address(p) if p and n else None
