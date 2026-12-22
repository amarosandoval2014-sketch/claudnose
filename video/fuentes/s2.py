from hero import *
s,b,c=scene(18,drops=4200)
k=cam(70,3.2); rng=random.Random(7)
spr=mat('spr',(1,.9,.78),0,0,1,1.33,emit=.05,ecol=(1,.7,.4)); fo=mat('foam',(.93,.76,.55),.35,emit=.06,ecol=(1,.75,.5)); 
parts=[]
for i in range(1500):
    a=rng.uniform(0,6.283);sp=rng.uniform(.5,2.6)*(.5+rng.random()*.5);el=rng.uniform(.75,1.5)
    t0=rng.random()**2*.9
    parts.append((a,Vector((math.cos(a)*math.cos(el)*sp,math.sin(a)*math.cos(el)*sp,math.sin(el)*sp)),t0,min(.0085,.0016*math.exp(rng.gauss(.35,.55)))))
foam=[]
for i in range(5200):
    a=rng.uniform(0,6.283);u=rng.random();foam.append((a,u,rng.choice([.005,.006,.007,.008,.011]),rng.random()))
dyn=[]
CP=Vector((.55,-2.55,2.62))
def f(i):   # i in 24fps frames, 0..95 ; pop at 48
    global dyn
    for o in dyn: m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m)
    dyn=[]
    t=(i-48)/24; push=min(i,60)/60
    sh=math.exp(-max(t,0)*5)*.012 if t>=0 else 0
    loc=CP+Vector((.0,-.28*(1-push),.0))+Vector((math.sin(i*2.1)*sh,0,math.cos(i*2.7)*sh)); tg=Vector((0,0,2.26+.10*max(0,min(1,t/1.2))))
    look(k,loc,tg,loc.length and (Vector((0,0,2.33))-loc).length-.12)
    if t<0:
        q=max(0,(t+.6)/.6); c.location=(rng.uniform(-1,1)*.002*q,0,q*q*.008);c.rotation_euler=(rng.uniform(-1,1)*.02*q,rng.uniform(-1,1)*.02*q,0)
        return
    # cap: burst, hang slow, then fly to lens
    u=min(1,t/2); P0=Vector((0,0,0));P1=Vector((-.10,-.05,.42));P2=Vector((-.02,-.5,.40));
    end=loc+(tg-loc).normalized()*.30-Vector((0,0,2.36))
    e=1-(1-u)**2.2
    p=(P0*(1-e)**3+P1*3*e*(1-e)**2+P2*3*e*e*(1-e)+end*e**3)
    # spin about its own centre (cap centre z=2.36)
    d=(loc-tg).normalized(); qf=d.to_track_quat('Z','Y'); q0=Euler((0,0,0)).to_quaternion()
    sp=Euler((-(1-e)*9.4*(1 if e>0 else 0),(1-e)*2.2,0)).to_quaternion()
    k1=min(1,e*2.2); q=(sp@qf) if e>.02 else q0
    if e<=.3: q=q0.slerp(sp@qf,e/.3)
    M=Matrix.Translation(p+Vector((0,0,2.36)))@q.to_matrix().to_4x4()@Matrix.Translation(Vector((0,0,-2.36)))
    c.matrix_local=M
    its=[]
    for a,v,t0,r in parts:
        tt=t*.75-t0
        if tt<=0: continue
        dr=(1-math.exp(-1.6*tt))/1.6; P=Vector((math.cos(a)*.08,math.sin(a)*.08,2.39))+v*dr+Vector((0,0,-1.1*tt*tt)); V=v*math.exp(-1.6*tt)+Vector((0,0,-2.2*tt))
        if P.z<1.9: continue
        R=V.to_track_quat('Z','Y').to_matrix(); its.append((P,(r,r,r*(1+V.length*1.1)),R))
    if its: dyn.append(blobs('spray',its,spr,None,2))
    g=max(0,min(1,(t-.05)/.8)); its=[]
    for a,u2,r,ph in foam:
        if u2>g: continue
        h=u2/max(g,.01)
        if ph<.5: R=.125*math.sqrt(rng.random() if False else (ph/.5)); z=2.30+.10*g+.075*g*math.cos(R/.13*1.45)*(.6+.4*h)
        else:      # overflow running down the neck in tongues
            L=.42*g*(.12+.88*abs(math.sin(a*1.5+1)))**2.2; z=2.41-L*((ph-.5)/.5); R=(.165 if z>2.24 else .15 if z>2.1 else .155)
        rr=r*(.8+.25*math.sin(ph*50+t*6)); R+=.006*math.sin(a*7+z*40)+.004*math.sin(ph*300);its.append(((R*math.cos(a),R*math.sin(a),z),(rr,rr,rr),None))
    if its: dyn.append(blobs('foam',its,fo,None,2))
fr=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else list(range(0,48,6))+[46]+list(range(48,96))
if __name__=='__main__': go('fr/s2/%04d.png',fr,f)
