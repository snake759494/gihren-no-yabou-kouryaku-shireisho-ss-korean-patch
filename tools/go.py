# 사용: go.py cue키(o|k) 시작상태|- 끝상태|- 출력png "명령들"  명령: 숫자=대기, 키[*n], ! = 화면
import sys,glob,math; sys.path.insert(0,'tools')
from ret import *
def cue(k): return (glob.glob(W+'../rom/*Japan*.cue')[0] if k=='o' else glob.glob(W+'../rom/*Korean*.cue')[0]).replace('\\','/')
def play(e,cmds,ims=None):
    for c in cmds.split():
        if c=='!': ims.append(e.shot())
        elif c.isdigit(): e.run(int(c))
        else:
            k,_,n=c.partition('*')
            for _ in range(int(n or 1)): e.press(k.replace('+',' '))
def sheet(ims,fn,cols=3):
    w=max(i.width for i in ims);h=max(i.height for i in ims); s=Image.new('RGB',(w*min(cols,len(ims)),h*math.ceil(len(ims)/cols)),(255,0,255))
    for k,m in enumerate(ims): s.paste(m,(k%cols*w,k//cols*h))
    s.save(fn)
if __name__=='__main__':
    k,a,b,fn,cm=sys.argv[1:6]; e=Emu(cue(k)); 
    if a!='-': e.run(2); e.load(open(W+f'st/{a}','rb').read()); 
    ims=[]; play(e,cm,ims)
    if b!='-': open(W+f'st/{b}','wb').write(e.state())
    if ims: sheet(ims,W+'png/'+fn)
