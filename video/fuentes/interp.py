import cv2,numpy as np,sys,glob,os
cv2.setNumThreads(2)
def go(d,off,last):
    K=sorted(int(os.path.basename(x)[:4]) for x in glob.glob(f'fr/{d}/*.png'));mul=2 if d=='s1' else 1
    rd=lambda k:cv2.imread(f'fr/{d}/{k:04d}.png')
    def out(im,f):
        im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(im,(0,0),1.6);im=cv2.addWeighted(im,1.35,b,-.35,0)
        p=f'pl/{f:04d}.jpg'
        if os.path.lexists(p):os.remove(p)
        cv2.imwrite(p,im,[1,97])
    dis=cv2.DISOpticalFlow_create(2);h,w=720,1280;gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    for a,b in zip(K,K[1:]+[None]):
        A=rd(a);out(A,off+a*mul)
        if b is None:
            for f in range(a*mul+1,last):out(A,off+f)
            break
        n=(b-a)*mul
        if n==1:continue
        B=rd(b);ga,gb=cv2.cvtColor(A,6),cv2.cvtColor(B,6);F=dis.calc(ga,gb,None);G=dis.calc(gb,ga,None)
        for j in range(1,n):
            t=j/n
            wa=cv2.remap(A,gx-F[...,0]*t,gy-F[...,1]*t,1,borderMode=cv2.BORDER_REPLICATE);wb=cv2.remap(B,gx-G[...,0]*(1-t),gy-G[...,1]*(1-t),1,borderMode=cv2.BORDER_REPLICATE)
            out(cv2.addWeighted(wa,1-t,wb,t,0),off+a*mul+j)
d=sys.argv[1];go(d,{'s1f':0,'s2':96,'fr':384,'cl':456}[d],{'s1f':96,'s2':96,'fr':72,'cl':72}[d])
