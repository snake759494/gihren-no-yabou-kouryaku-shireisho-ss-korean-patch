import sys,struct,os,ctypes; sys.path.insert(0,'tools')
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from film import *; from cvid import *; import subs
def mk(m,D):
    p=W+f'fs/MOVIE{m}.CAK'; d,i,S=load(p); vi=[k for k,s in enumerate(S) if s[2]!=0xffffffff]
    F=[d[i['hlen']+S[k][0]:i['hlen']+S[k][0]+S[k][1]] for k in vi]; tm=[(S[k][2]&0x7fffffff)/i['base'] for k in vi]
    sb=[]
    for s,e,ls in subs.times(m,D[m]):
        a=next((k for k,t in enumerate(tm) if t>=s-.02),len(tm)); b=next((k for k,t in enumerate(tm) if t>=e-.02),len(tm))
        if b>a: sb.append((a,b,ls))
    O=convert(F,sb); new=dict(zip(vi,O)); out=bytearray(); tb=bytearray()
    for k,s in enumerate(S):
        x=new.get(k) or d[i['hlen']+s[0]:i['hlen']+s[0]+s[1]]; tb+=struct.pack('>4I',len(out),len(x),s[2],s[3]); out+=x
    h=bytearray(d[:i['hlen']]); h[64:64+len(tb)]=tb; r=bytes(h)+bytes(out); assert S[-1][0]+S[-1][1]+i['hlen']<=len(d)
    tail=len(d)-(S[-1][0]+S[-1][1]+i['hlen'])
    open(W+f'out/mov/MOVIE{m}.CAK','wb').write(r); print(m,len(sb),'크기변화',len(r)-len(d),'꼬리',tail,'프레임 최대증가',max(len(y)-len(x) for x,y in zip(F,O)),flush=True)
if __name__=='__main__':
    D=subs.load()
    for m in sys.argv[1:]: mk(m,D)
