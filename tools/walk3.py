# 3차: 콘티 매 쪽 위/아래를 게임 화면으로 찍어 원고 그림(out/conte)과 대조
import sys; sys.path.insert(0,'tools'); from go import *; import numpy as np, conte
N=[10,29,6,6,14,7,8,6,5,5,4,5,8,5,3,6,4,9,6,8,10,6,4,6,4,5,6,3,4,5]
a=int(sys.argv[1]); s0,s1=(int(x) for x in sys.argv[2].split('-')); first=14+sum(N[:a])
from seg import page
import idx
def want(i):
    r=open(f'out/conte/{i}.bin','rb').read(); r0=idx.raw(i)
    return page.__wrapped__(i) if False else r
P=conte.spec()
e=Emu(cue('k')); e.run(2); e.load(open('st/k_top','rb').read()); ims=[]
play(e,'down*2 40 b 200'+(f' down*{a} 30' if a else '')+' b 220',ims)
if s0: play(e,f'r2*{s0} 60',ims) if s0<3 else [play(e,'r2 100',ims) for _ in range(s0)]
bad=[]
for q in range(s0,min(s1,N[a])):
    g=conte.render(first+q,P.get(first+q,[])).astype(int)*17
    for y in ('top','bot'):
        if y=='bot': e.run(70,'down'); e.run(10)
        z=np.asarray(e.shot()).astype(int).mean(2)[:, 16:336]
        best=min((np.abs(z[8:176]-g[t+8:t+176,:320]).mean(),t) for t in range(0,g.shape[0]-175))
        if best[0]>14: bad.append((first+q,y,round(best[0],1),best[1]))
        if q in (s0,): print(first+q,y,round(best[0],1),best[1])
    if q+1<min(s1,N[a]): play(e,'r2 110',ims)
print('검사',a,s0,s1,'불일치',bad,flush=True)
