import numpy as np
from PIL import Image,ImageFilter
rng=np.random.default_rng(4)
W,H=2400,1350
def mk(seed,n,dim):
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    a=np.zeros((H,W,3),np.float32)
    g=np.exp(-(((x-W*.5)/(W*.45))**2+((y-H*.55)/(H*.5))**2))
    a+=g[...,None]*np.array([.20,.045,.02])+np.array([.018,.006,.008])
    # tree dark green mass on right
    m=np.exp(-(((x-W*.78)/(W*.16+ (y/H)*W*.10))**2)); a=a*(1-.6*m[...,None])+m[...,None]*np.array([.008,.035,.018])
    cols=np.array([[1,.62,.22],[1,.72,.35],[1,.5,.15],[1,.1,.06],[1,.85,.6]])
    for i in range(n):
        if rng.random()<.55:
            cy=rng.uniform(.05,1)*H; cx=W*.78+rng.normal()*(W*.05+cy/H*W*.11)
        else: cx,cy=rng.uniform(0,W),rng.uniform(0,H)
        r=rng.uniform(16,52); c=cols[rng.choice(5,p=[.35,.25,.15,.15,.1])]*rng.uniform(.25,1.3)
        x0,x1=int(max(0,cx-r-4)),int(min(W,cx+r+4));y0,y1=int(max(0,cy-r-4)),int(min(H,cy+r+4))
        if x1<=x0 or y1<=y0: continue
        d=np.hypot(x[y0:y1,x0:x1]-cx,y[y0:y1,x0:x1]-cy)
        k=np.clip((r-d)/3,0,1)*(.65+.35*(d/r)**3)
        a[y0:y1,x0:x1]+=k[...,None]*c*.8
    return a
a=mk(4,230,0)
im=Image.fromarray((np.clip(a,0,1)**(1/2.2)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(3)); im.save('tex/bokeh.png')
