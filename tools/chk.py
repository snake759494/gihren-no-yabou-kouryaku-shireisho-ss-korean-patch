import cv2,sys,numpy as np
cv2.setNumThreads(1)
for m in sys.argv[1:]:
    K=cv2.VideoCapture(f'out/mov/MOVIE{m}.CAK'); O=cv2.VideoCapture(f'fs/MOVIE{m}.CAK')
    if not K.isOpened(): print(m,'열기 실패'); continue
    n=0; T=[]; up=0; fps=K.get(5)
    while 1:
        a,x=K.read(); b,y=O.read()
        if not(a and b): break
        d=np.abs(x[:100].astype(int)-y[:100]).max(); up=max(up,int(d)); 
        if n%int(max(1,round(fps*2.2)))==int(fps): T.append(x)
        n+=1
    print(m,x.shape if a else '', '프레임',n,'끝 일치',a==b,'fps',round(fps,2),'윗부분 최대차',up,flush=True)
    h,w=T[0].shape[:2]; T=[cv2.resize(t,(320,int(320*h/w))) for t in T]; T+= [T[0]*0]*(-len(T)%5)
    for p in range(0,len(T),25): cv2.imwrite(f'png/mv{m}_{p//25}.png',np.vstack([np.hstack(T[k:k+5]) for k in range(p,min(p+25,len(T)),5)]))
