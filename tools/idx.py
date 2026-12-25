import struct,sys
sys.stdout.reconfigure(encoding='utf-8')
W=__import__('os').getcwd().replace(chr(92),'/')+'/'
ix=open(W+'fs/1','rb').read(); D=open(W+'fs/2','rb').read()
ent=[(int.from_bytes(ix[i:i+3],'big'),int.from_bytes(ix[i+3:i+5],'big')) for i in range(0,len(ix),5)]
def raw(i): s,n=ent[i]; return D[s*2048:(s+n)*2048]
if __name__=='__main__':
    print(len(ent),len(D)//2048, len(D)%2048)
    for i,(s,n) in enumerate(ent): print(i,s,n,raw(i)[:28].hex(' ',4))
