import mido,subprocess,random,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;TPB=480;DUR=36.5;rng=random.Random(3);nr=np.random.default_rng(5)
N={}
def add(tr,b,n,d,v): N.setdefault(tr,[]).append((b,n,d,v))
B=lambda bar:(bar-1)*4
# melody (D major), bars 5-16
M={5:[(69,1),(74,.5),(76,.5),(78,1),(81,1)],6:[(83,.75),(81,.25),(78,1),(74,1),(78,1)],7:[(79,1),(83,.5),(81,.5),(79,1),(74,1)],8:[(76,.5),(78,.5),(79,.5),(78,.5),(76,2)],
9:[(81,1),(78,.5),(79,.5),(81,1),(86,1)],10:[(83,.75),(85,.25),(86,1),(83,1),(79,1)],11:[(81,.5),(79,.5),(78,.5),(76,.5),(73,1),(76,1)],12:[(74,2),(78,.5),(79,.5),(81,.5),(83,.5)],
13:[(86,1),(83,1),(85,1),(81,1)],14:[(81,1),(78,1),(83,1),(78,1)],15:[(79,1),(78,.5),(79,.5),(83,2)],16:[(81,1),(79,.5),(76,.5),(73,1),(76,1)]}
D=[50,57,62,66,69];C={'D':(38,[62,66,69]),'Bm':(35,[59,62,66]),'G':(43,[59,62,67]),'A':(45,[61,64,69]),'A7':(45,[61,64,67]),'DF':(42,[62,66,69]),'Fm':(42,[61,66,69]),'Em':(40,[59,64,67])}
H={1:['D','D'],2:['G','D'],3:['Em','A7'],4:['D','A7'],5:['D','D'],6:['Bm','Bm'],7:['G','G'],8:['A7','A7'],9:['DF','DF'],10:['G','G'],11:['A7','A7'],12:['D','D'],13:['G','A'],14:['Fm','Bm'],15:['Em','Em'],16:['A7','A7']}
# intro bars1-2: celesta motif
for i,n in enumerate([74,78,81,86,83,81,78,81]): add('cel',i*.5,n,.6,74)
for i,n in enumerate([79,83,86,90,86,81,78,74]): add('cel',4+i*.5,n,.6,78)
for bar in(1,2):
    for h in(0,1):
        r,c=C[H[bar][h]]
        for n in c: add('str',B(bar)+h*2,n,2.05,46)
        add('hp',B(bar)+h*2,r+12,2,60)
# bar3 build: tremolo rising, ends at 5.5s = beat 11
for k,(b,ns) in enumerate([(8,[64,67,71]),(9,[66,69,73]),(10,[67,71,76])]):
    for n in ns: add('trem',b,n,1.02,60+k*18)
for i,n in enumerate([76,79,83,88,85,88]): add('cel',8+i*.5,n,.5,70+i*4)
for i in range(12): add('timp',8+i*.25,45,.25,34+i*5)
# beat 12 (6.0 s): the pop is alone; harp gliss + shimmer, pickup
gl=[50,54,57,62,66,69,74,78,81,86,90,93,98]
for i,n in enumerate(gl): add('hp',12.5+i*.11,n,2.2,62+i*3)
for n in(62,66,69,74): add('str',12.5,n,2.0,64)
add('hrn',12.5,50,2,70);add('hrn',12.5,57,2,70)
for i,n in enumerate([69,71,73,76]): add('vln',14+i*.5,n,.5,84+i*6);add('fl',14+i*.5,n+12,.5,76+i*5)
for n in(61,64,67): add('str',14.5,n,1.5,72)
for i in range(8): add('timp',14+i*.25,45,.25,40+i*7)
for bar,notes in M.items():
    b=B(bar);big=bar>=9
    for n,d in notes:
        add('vln',b,n,d*.96,100);add('vln2',b,n-12,d*.96,80 if not big else 92)
        if bar%4 in(1,2) or bar>=13: add('fl',b,n+12,d*.9,72)
        if d>=.5: add('glk',b,n+12,d,66 if not big else 76)
        if bar>=13: add('hrn',b,n-12,d*.95,86)
        b+=d
    for h in(0,1):
        r,c=C[H[bar][h]];q=B(bar)+h*2
        add('bass',q,r,.5,96);add('bass',q+1,r+(7 if r<43 else -5),.5,84);add('cb',q,r-0,1.8,64)
        for o in(.5,1.5):
            for n in c: add('piz',q+o,n,.3,78);
        for n in c: add('str',q,n,2.02,54 if not big else 66)
        arp=[c[0],c[1],c[2],c[0]+12,c[1]+12,c[2]+12,c[0]+12,c[2]]
        for i,n in enumerate(arp): add('hp',q+i*.25,n+12,.5,44)
# counter line horns bars 7-12
for b,n,d in[(24,55,2),(26,59,2),(28,57,2),(30,61,2),(32,57,3),(35,54,1),(36,59,2),(38,62,2),(40,61,2),(42,57,2),(44,54,3),(47,57,1)]: add('hrn',b,n,d*.97,74)
for b in(16,32,48,56): 
    add('timp',b,38,1,96);
for i in range(16): add('timp',60+i*.25,45,.25,40+i*4)
# final (beat 64 = 32 s)
for n in(38,50,57,62,66,69,74): add('str',64,n,5,96)
for n in(74,78,81,86): add('vln',64,n,5,98)
for n in(50,57,62,66): add('hrn',64,n,4.6,92)
add('cb',64,26+12,5,100);add('timp',64,38,2,118)
for i,n in enumerate(gl): add('hp',64+i*.09,n,3,80)
for i,n in enumerate([86,90,93,98]): add('glk',65+i*.5,n,1.5,72);add('cel',65+i*.5,n-12,1.5,70)
for b in(16,32,48,56,64,66): add('tub',b,74 if b!=48 else 67,3,72)
I={'vln':(48,.05,62,1.0),'vln2':(48,.0,40,.8),'str':(49,-.1,64,.62),'trem':(44,0,64,.9),'fl':(73,.15,50,.5),'glk':(9,.3,60,.42),'cel':(8,.25,60,.95),'hp':(46,-.35,60,.75),'hrn':(60,-.25,64,.62),'piz':(45,.2,64,.8),'bass':(45,.1,64,.9),'cb':(43,.2,64,.75),'timp':(47,-.1,64,.7),'tub':(14,-.3,64,.4)}
mix=np.zeros((int(DUR*SR),2))
for tr,(prog,pan,cc,g) in I.items():
    mf=mido.MidiFile(ticks_per_beat=TPB);t=mido.MidiTrack();mf.tracks.append(t);t.append(mido.MetaMessage('set_tempo',tempo=500000))
    ev=[(0,mido.Message('program_change',program=prog)),(0,mido.Message('control_change',control=7,value=110)),(0,mido.Message('control_change',control=91,value=70)),(0,mido.Message('control_change',control=93,value=0)),(0,mido.Message('control_change',control=10,value=int(64+pan*60)))]
    for b,n,d,v in N[tr]:
        j=rng.gauss(0,.006);s=max(0,int((b+j)*TPB));ev+=[(s,mido.Message('note_on',note=n,velocity=max(1,min(127,int(v+rng.gauss(0,3)))))),(s+int(d*TPB*.99),mido.Message('note_off',note=n))]
    ev.sort(key=lambda x:(x[0],x[1].type!='note_off'));p=0
    for s,m in ev:m.time=s-p;p=s;t.append(m)
    mf.save(f'm_{tr}.mid')
    subprocess.run(['fluidsynth','-ni','-q','-g','.7','-r',str(SR),'-o','synth.reverb.room-size=0.75','-o','synth.reverb.level=0.55','-o','synth.reverb.damp=0.3','-o','synth.reverb.width=0.9','-F',f'm_{tr}.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f'm_{tr}.mid'],check=True)
    sr,a=wavfile.read(f'm_{tr}.wav');a=a.astype(float)/32768
    rms=np.sqrt((a[np.abs(a).max(1)>.002]**2).mean());a=a*(.09/rms)*g;n=min(len(a),len(mix));mix[:n]+=a[:n]
# strings attack late: nothing. sleigh bells
def bell(v,dur=.22):
    n=int(dur*SR);t=np.arange(n)/SR;o=np.zeros((n,2))
    for k in range(9):
        t0=nr.uniform(0,.03);f=nr.uniform(4200,9800);e=np.exp(-np.clip(t-t0,0,9)*nr.uniform(18,34))*(t>=t0);w=np.sin(2*np.pi*f*t+nr.uniform(0,6))+.5*np.sin(2*np.pi*f*1.51*t)
        p=nr.uniform(.2,.8);o[:,0]+=w*e*(1-p);o[:,1]+=w*e*p
    return o*v
def put(a,t,x,g=1):
    s=int(t*SR);n=min(len(x),len(a)-s)
    if n>0:a[s:s+n]+=x[:n]*g
sl=np.zeros_like(mix)
for i in range(0,16): 
    if i<11 or i>13: put(sl,i*.5,bell(.020 if i%2 else .03))
for i in range(32,128):
    acc=[1,.35,.7,.35][i%4]; put(sl,i*.25*1.0,bell(.030*acc))
for i in range(10): put(sl,32+i*.06,bell(.05*(1-i/12)))
put(sl,33,bell(.025,.4));put(sl,34,bell(.018,.5))
# suspended cymbal swells / crash
def cym(rise,fall,g):
    n=int((rise+fall)*SR);t=np.arange(n)/SR;x=nr.normal(size=(n,2));x=sosfilt(butter(2,[3500,14000],'band',fs=SR,output='sos'),x,axis=0)
    e=np.where(t<rise,(t/max(rise,1e-3))**2.5,np.exp(-(t-rise)*2.4));return x*e[:,None]*g
cy=np.zeros_like(mix)
put(cy,4.6,cym(.95,.12,.10));put(cy,7.0,cym(1,1.8,.09));put(cy,15.2,cym(.8,1.6,.06));put(cy,22.9,cym(1.1,1.6,.05));put(cy,30.6,cym(1.4,3,.10))
mix=sosfilt(butter(1,2500,'high',fs=SR,output='sos'),mix,axis=0)*.45+mix;music=mix+sl*2.4+cy*.4
# breath before the pop
t=np.arange(len(music))/SR;duck=np.ones(len(t));duck[(t>5.62)&(t<6.2)]=0
k=int(.09*SR);duck=np.convolve(duck,np.ones(k)/k,'same');music*=(.25+.75*duck)[:,None]
wavfile.write('music.wav',SR,(music/np.abs(music).max()*.9*32767).astype('int16'))
print('ok',np.abs(music).max())
