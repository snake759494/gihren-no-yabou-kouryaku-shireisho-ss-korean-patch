import sys; sys.path.insert(0,'tools')
from tex import *; import conte
a,b=int(sys.argv[1]),int(sys.argv[2]); P=conte.spec(); w=[]
for i in range(a,b):
    im=conte.render(i,P.get(i,[]),w).astype(np.uint8); r=bytearray(raw(i)); L,px,pal,size,off=parse(bytes(r)); x0=min(t[3] for t in L); y0=min(t[4] for t in L)
    ys=max(v for t in L for v in t[4::2])-y0+1; xs=max(v for t in L for v in t[3::2])-x0+1; assert im.shape==(ys,xs),(i,im.shape)
    for t in L:
        W1=(t[2]>>8)*8;h=t[2]&255; o=off+t[1]*8; d=im[t[4]-y0:t[4]-y0+h,t[3]-x0:t[3]-x0+W1]
        D=np.zeros((h,W1),np.uint8); D[:d.shape[0],:d.shape[1]]=d; r[o:o+W1*h//2]=((D[:,::2]<<4)|D[:,1::2]).tobytes()
    assert (image(bytes(r),4)==im).all(),i
    open(W+f'out/conte/{i}.bin','wb').write(r)
print(a,b,'끝',len(w))
