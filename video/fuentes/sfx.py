import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;nr=np.random.default_rng(11);DUR=36.5
o=np.zeros((int(DUR*SR),2))
F=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x,axis=0)
T=lambda d:np.arange(int(d*SR))/SR
def put(t,x,g=1,pan=0):
    if x.ndim==1:x=np.stack([x*(1-max(pan,0)),x*(1+min(pan,0))],1)
    s=int(t*SR);n=min(len(x),len(o)-s);o[s:s+n]+=x[:n]*g
def bubbles(t0,t1,rate,g,f0=700,f1=2600):
    for _ in range(int((t1-t0)*rate)):
        t=nr.uniform(t0,t1);d=nr.uniform(.012,.05);x=T(d);f=np.exp(nr.uniform(np.log(f0),np.log(f1)));w=np.sin(2*np.pi*(f*x+f*4*x*x))*np.exp(-x/d*4)*np.minimum(1,x/.001);put(t,w,g*nr.uniform(.2,1),nr.uniform(-.7,.7))
def fizz(t0,d,g,dec):
    t=T(d);h=F(nr.normal(size=(len(t),2)),4500,15000)*.35;cr=np.zeros((len(t),2));k=nr.random((len(t),2))<.004;cr[k]=nr.uniform(-1,1,k.sum())*3;cr=F(cr,2500,14000)
    e=np.exp(-t*dec)*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.2);put(t0,(h+cr)*e[:,None],g)
# 0-6 s gentle fizz inside the bottle
fizz(0,5.6,.035,.02);bubbles(.2,5.6,16,.05)
# creak of cap + POP at 6.0
for i in range(3): put(5.72+i*.07,F(nr.normal(size=int(.02*SR)),1800,5200)*np.hanning(int(.02*SR)),.12+.05*i)
t=T(.03);put(6.0,nr.normal(size=len(t))*np.exp(-t*220),.55)
t=T(.25);f=210+520*np.exp(-t*38);put(6.0,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*20),.95)
for fr,a,dk in[(2730,.22,22),(4410,.16,28),(6900,.10,36)]: t=T(.4);put(6.004,np.sin(2*np.pi*fr*t)*np.exp(-t*dk),a,.15)
fizz(6.01,2.4,.62,1.5);bubbles(6.1,9,60,.13)
# whooshes
def whoosh(c,d,g,lo=300,hi=3800):
    t=T(d);u=t/d;x=nr.normal(size=(len(t),2));a=F(x,lo,hi*.4);b=F(x,hi*.4,hi*1.6);e=np.exp(-((u-.62)/.2)**2);put(c-d*.62,(a+b*u[:,None])*e[:,None],g)
whoosh(8.0,1.0,.28);whoosh(12,.6,.14);whoosh(14.6,1.0,.2);whoosh(16,.6,.14);whoosh(22,.7,.18);whoosh(25,.6,.14);whoosh(28,.9,.18)
# haxball kicks
def kick(t0,g,p=0):
    t=T(.12);f=170+420*np.exp(-t*70);put(t0,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*42),g,p);n=T(.012);put(t0,F(nr.normal(size=len(n)),1500,6000)*np.exp(-n*300),g*.8,p)
for i,k in enumerate([9,10,10.5,11,11.5,12,12.5,13,13.5]): kick(k,.42,(-.4,.3)[i%2])
kick(14,.8)
# net + goal sparkle
t=T(.5);put(15.0,F(nr.normal(size=(len(t),2)),900,6500)*(np.exp(-t*9)*(1+.6*np.sin(2*np.pi*23*t)))[:,None],.32)
def ding(t0,fr,g,dk=5,p=0): t=T(1.4);put(t0,(np.sin(2*np.pi*fr*t)+.35*np.sin(2*np.pi*fr*2.76*t)*np.exp(-t*6)+.15*np.sin(2*np.pi*fr*5.4*t)*np.exp(-t*14))*np.exp(-t*dk),g,p)
for i,f in enumerate([1174.7,1480,1760,2349.3]): ding(15.02+i*.06,f,.07)
# bottle clink at 20.0
def clink(t0,g,s=1,p=0):
    t=T(1.1)
    for fr,a,dk in[(1910,.5,9),(2875,.8,11),(4320,.6,14),(5630,.4,18),(7810,.3,25)]: put(t0,np.sin(2*np.pi*fr*s*t+a)*np.exp(-t*dk)*np.minimum(1,t/.0006),a*g,p)
clink(20.0,.22);clink(20.035,.15,1.07,-.3);clink(20.06,.1,.94,.3);fizz(20.05,2,.13,1.2);bubbles(20.1,22,26,.07)
# CTA ui
for i,k in enumerate([22.0,22.5,23.0]): whoosh(k+.05,.3,.07,600,5000)
t=T(.03);put(26.0,F(nr.normal(size=len(t)),900,5000)*np.exp(-t*190),.45);t=T(.05);put(26.0,np.sin(2*np.pi*900*t)*np.exp(-t*90),.2)
ding(26.5,1760,.12,3.5,.2);ding(26.62,2349.3,.10,3.5,.2)
# end card
fizz(28.2,7.2,.045,.15);bubbles(28.4,35,15,.05);ding(32.0,2349.3,.05,2)
wavfile.write('sfx.wav',SR,(o/max(1,np.abs(o).max())*.95*32767).astype('int16'))
