import re,sys; sys.path.insert(0,'tools')
import numpy as np,kfont
from sil import phr
def load():
    D={}; k=None
    for l in open('trans/subs.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if re.fullmatch(r'\d{3}',l): k=l; D[k]=[]
        elif '|' in l: a,t=l.split('|'); s,e=map(float,a.split('-')); D[k].append((s,e,t.split('~')))
    return D
def times(m,items):
    E,dt=phr(m); L=np.convolve(20*np.log10(E+1),np.ones(9)/9,'same'); out=[]
    for s,e,ps in items:
        if len(ps)>1:
            w=[len(re.sub(r'[^가-힣0-9A-Z]','',p))+1.5*len(re.findall('[A-Z]',p))+1.2*len(re.findall(r'\d',p))+3 for p in ps]; T=sum(w); c=0; cut=[s]
            for z in w[:-1]:
                c+=z; t=s+(e-s)*c/T; r=1.3; i0,i1=int(max(cut[-1]+.8,t-r)/dt),int(min(e-.6,t+r)/dt)
                x=np.arange(i0,i1); cost=L[i0:i1]+np.abs(x*dt-t)*5; cut.append(float(x[cost.argmin()]*dt))
            cut.append(e); q=list(zip(cut,cut[1:],ps))
        else: q=[(s,e,ps[0])]
        out+=q
    # 짧은 틈은 이어 주고, 읽을 시간을 조금 더 줌
    R=[]
    for i,(s,e,t) in enumerate(out):
        n=out[i+1][0] if i+1<len(out) else 1e9; e2=min(n,e+.5) if n-e>.5 else n
        R.append((s,e2,t.split('/')))
    return R
if __name__=='__main__':
    D=load()
    for m,it in D.items():
        for s,e,ls in times(m,it):
            n=len(''.join(ls)); w=max(kfont.width(x,14) for x in ls)
            if w>336 or (e-s)<n/11 or len(ls)>3: print('확인',m,f'{s:.1f}-{e:.1f}',n,w,ls)
            if len(sys.argv)>1 and m in sys.argv: print(m,f'{s:.1f}-{e:.1f}',' / '.join(ls))
