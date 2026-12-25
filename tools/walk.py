# 게임 안에서 용어해설/콘티/동영상을 차례로 연다: walk.py 종류 시작 개수
import sys; sys.path.insert(0,'tools'); from go import *; import numpy as np
kd,a,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); t=sys.argv[4] if len(sys.argv)>4 else 'k'
e=Emu(cue(t)); e.run(2); e.load(open(W+f'st/{t}_top','rb').read()); ims=[]
if kd=='g':
    play(e,'down*3 40 b 200 b 200',ims)
    for i in range(a+n):
        if i>=a: ims.append(e.shot())
        play(e,'r2 100',ims)
elif kd=='c':   # 목차 항목 a번부터 n개, 항목마다 모든 쪽
    play(e,f'down*2 40 b 200 down*{a} 30' if a else 'down*2 40 b 200',ims)
    for k in range(n):
        play(e,'b 220',ims); prev=None
        for q in range(45):
            s=e.shot(); z=np.asarray(s).astype(int)
            if prev is not None and np.abs(z-prev).mean()<.05: break
            prev=z; ims.append(s); play(e,'r2 110',ims)
        play(e,'a 200 down 30',ims)
else:
    play(e,f'down 40 b 200 down*{a} 30' if a else 'down 40 b 200',ims)
    for k in range(n): play(e,'b 420',ims); ims.append(e.shot()); play(e,'500',ims); ims.append(e.shot()); play(e,'a 150',ims); ims.append(e.shot()); play(e,'down 30',ims)
sheet(ims,W+f'png/w{t}{kd}{a:03d}.png',6); print(kd,a,len(ims))
