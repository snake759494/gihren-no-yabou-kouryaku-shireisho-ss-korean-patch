import sys; sys.path.insert(0,'tools')
from tex import *
import cv2
from scipy import ndimage as ni
def page(i): return image(raw(i),4)
def runs(m,L,ax):
    k=np.ones((1,L) if ax else (L,1),np.uint8)
    return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,k).astype(bool)
def lines(im):
    d=(im<12); c=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((1,3),np.uint8)); r=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,1),np.uint8))
    return runs(c,45,1)&d, runs(r,45,0)&d
def cols(im):
    h,v=lines(im); s=v.sum(0); 
    xs=[]; 
    for x in np.argsort(-s):
        if s[x]<90: break
        if all(abs(x-y)>6 for y in xs): xs.append(int(x))
    return sorted(xs)
def segs(im,gx=5,gy=3):
    h,v=lines(im); d=(im<11)&~h&~v
    m=cv2.morphologyEx(np.pad(d,8).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((gy*2+1,gx*2+1),np.uint8))[8:-8,8:-8]
    # 세로줄은 문단을 가른다
    xs=cols(im)
    for x in xs:
        if x>120: m[:,max(0,x):x+1]=0
    lab,n=ni.label(m); out=[]
    for k,sl in enumerate(ni.find_objects(lab)):
        y,x=sl; mm=(lab[sl]==k+1)&d[sl]
        if mm.sum()<12: continue
        ys,xx=np.where(mm); out.append((x.start+int(xx.min()),y.start+int(ys.min()),x.start+int(xx.max())+1,y.start+int(ys.max())+1,int(mm.sum())))
    return sorted(out,key=lambda b:(b[1]//12,b[0]))
def view(i,S=2.4):
    im=page(i); g=cv2.resize((im*17).astype(np.uint8),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC); g=cv2.cvtColor(g,cv2.COLOR_GRAY2BGR)
    for x in range(0,320,20): cv2.line(g,(int(x*S),0),(int(x*S),4 if x%100 else 10),(0,0,255),1); 
    for y in range(0,400,20):
        cv2.line(g,(0,int(y*S)),(4,int(y*S)),(0,0,255),1); cv2.putText(g,str(y),(5,int(y*S)+4),0,.32,(0,0,255))
    for x in range(20,320,20): cv2.putText(g,str(x),(int(x*S)-8,14),0,.32,(0,0,255))
    cv2.putText(g,f'#{i}',(330,30),0,.6,(255,0,0),2)
    return g
if __name__=='__main__':
    for n in range(int(sys.argv[1]),int(sys.argv[2]),2): 
        Image.fromarray(np.hstack([view(n),view(n+1) if n<220 else np.zeros((960,768,3),np.uint8)])[:,:,::-1]).save(W+f'png/p{n}.png')
