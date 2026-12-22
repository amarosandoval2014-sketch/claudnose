from lib import *
s=reset(1280,720,18);world((.02,.025,.06),.35);s.cycles.max_bounces=5
rng=random.Random(2)
wall=mat('wall',(.42,.13,.085),.85);wood=mat('wood',(.10,.045,.02),.5);bk=mat('blk',(.01,.01,.012),.3)
def box(c,d,m,bev=.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=bpy.context.object;o.scale=d;o.data.materials.append(m)
    if bev:
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=5;o.data.polygons.foreach_set('use_smooth',[True]*6)
    return o
box((0,4.3,1.5),(10,.1,5),wall);box((0,1,-.05),(10,9,.1),wood)
# TV
tm=bpy.data.materials.new('tv');tm.use_nodes=True;t=tm.node_tree;t.nodes.clear();im=t.nodes.new('ShaderNodeTexImage');e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=1.7;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(im.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
tw,tz=2.9,1.95;h=tw*9/16
obj('scr',[(-tw/2,4.12,tz-h/2),(tw/2,4.12,tz-h/2),(tw/2,4.12,tz+h/2),(-tw/2,4.12,tz+h/2)],[(0,1,2,3)],tm,False,None,[[(0,0),(1,0),(1,1),(0,1)]])
box((0,4.2,tz),(tw+.1,.14,h+.1),bk,.02);box((0,4.0,.45),(3.6,.5,.5),wood,.03)
# garland & bulbs
cols=[(1,.6,.2),(1,.12,.05),(1,.75,.4)]
bm_=[mat('b%d'%i,c,emit=9,ecol=c) for i,c in enumerate(cols)]
gr=mat('pine',(.015,.085,.03),.5)
B=[[],[],[]]
for i in range(54):
    x=-3.6+i*.136;z=3.12-.16*math.sin((i%13.5)/13.5*math.pi);B[i%3].append(((x,4.1,z),(.028,)*3,None))
for j in range(6): pine((-3.7+j*1.25,4.15,3.12),(0,.05*(-1)**j,0),1.25,j,170,gr,False)
# tree
v=[]
tx,ty=-2.75,3.1
for i in range(120):
    z=.35+2.5*(i/120);r=.98*(1-(z-.35)/2.6)
    pine((tx,ty,z),(0,.35,i*2.4),max(.15,r),i+20,70,gr,i%3==0)
rd=mat('or',(.6,.008,.015),.12,.5,coat=1);gd=mat('gold',(1,.62,.2),.22,1)
for i in range(150):
    z=.4+2.35*rng.random()**1.2;r=1.0*(1-(z-.35)/2.6);a=rng.uniform(0,6.283);B[i%3].append(((tx+r*math.cos(a),ty+r*math.sin(a),z-.1*r),(.026,)*3,None))
for i in range(34):
    z=.4+2.1*rng.random();r=.93*(1-(z-.35)/2.6);a=rng.uniform(3,6.4);sphere('o',(tx+r*math.cos(a),ty+r*math.sin(a),z-.12),.07,[rd,gd][i%2])
st=mat('star',(1,.7,.25),.3,emit=8,ecol=(1,.65,.2));sphere('st',(tx,ty,2.98),.1,st)
for i in range(3): blobs('bul%d'%i,B[i],bm_[i],None,1);bm_[i].cycles.emission_sampling='NONE'
for x,y,sz,m in[(-1.9,2.6,.4,rd),(-1.65,3.2,.3,gd),(2.5,3.3,.45,rd),(2.95,3.0,.3,gd)]: box((x,y,sz/2),(sz,sz,sz),m,.01)
# sofa
sf=mat('sofa',(.10,.03,.028),.9,sheen=.5);bump(sf,60,.2);box((0,-.05,.45),(4.1,.36,.95),sf,.14);box((0,.45,.25),(4.0,1,.45),sf,.1)
for x in(-2.15,2.15): box((x,.35,.38),(.32,1.2,.75),sf,.12)
th=mat('throw',(.8,.76,.7),.95,sheen=.5);bump(th,30,.6,.03);box((1.35,-.06,.62),(.85,.42,.72),th,.15)
# people
skin=[mat('sk%d'%i,c,.55) for i,c in enumerate([(.55,.30,.19),(.36,.18,.10),(.62,.36,.25),(.45,.24,.14)])]
hair=[mat('ha%d'%i,c,.45,sheen=.3) for i,c in enumerate([(.02,.012,.008),(.05,.02,.01),(.16,.07,.025),(.015,.01,.01)])]
clo=[mat('cl%d'%i,c,.92,sheen=.5) for i,c in enumerate([(.45,.012,.02),(.75,.70,.60),(.03,.17,.09),(.48,.30,.06)])]
for m in clo: bump(m,45,.45,.02)
wh=mat('fur',(.9,.9,.9),1,sheen=.6);bump(wh,60,.8,.03)
def cyl(m,r1,r2):
    pr=[];n=8
    for i in range(n+1): pr.append((r1*math.sin(i/n*math.pi/2),-r1*math.cos(i/n*math.pi/2)))
    for i in range(n+1): pr.append((r2*math.cos(i/n*math.pi/2),1+r2*math.sin(i/n*math.pi/2)))
    return pr
def limb(m,r1,r2,L):
    pr=[(r1*math.sin(i/8*math.pi/2),-r1*math.cos(i/8*math.pi/2)) for i in range(9)]+[(r2*math.cos(i/8*math.pi/2),L+r2*math.sin(i/8*math.pi/2)) for i in range(9)]
    o=lathe('limb',pr,24,m);o.rotation_mode='QUATERNION';return o
def aim(o,a,b): o.location=a;o.rotation_quaternion=(b-a).to_track_quat('Z','Y')
P=[]
for n,x in enumerate((-1.32,-.42,.48,1.35)):
    r=bpy.data.objects.new('p',None);bpy.context.collection.objects.link(r)
    tor=lathe('torso',spline([(0,-.45),(.19,-.43),(.215,.2),(.235,.38),(.225,.5),(.15,.585),(.07,.62),(0,.63)],5),36,clo[n],r);tor.scale=(1,.72,1)
    hd=bpy.data.objects.new('h',None);bpy.context.collection.objects.link(hd);hd.parent=r;hd.location=(0,.02,.80)
    lathe('neck',[(.06,-.25),(.055,0)],20,skin[n],hd);sphere('head',(0,0,0),.115,skin[n],hd,4,(.88,1,1.14))
    for sx in(-1,1): sphere('ear',(sx*.105,.01,-.01),.028,skin[n],hd,2,(.5,.8,1.2))
    if n==3: tor2=lathe('hood',[(.0,.52),(.12,.5),(.17,.56),(.15,.64),(.10,.64)],30,clo[n],r)
    if n==1:   # long hair + headset
        sphere('hair',(0,-.02,.02),.128,hair[n],hd,4,(.98,1,1.1));lathe('long',spline([(0,-.34),(.09,-.34),(.125,-.2),(.128,0),(.05,.06)],5),30,hair[n],hd).location=(0,-.03,0)
        bpy.ops.mesh.primitive_torus_add(major_radius=.142,minor_radius=.014,rotation=(math.pi/2,0,0));q=bpy.context.object;q.parent=hd;q.location=(0,0,.02);q.data.materials.append(bk)
        for sx in(-1,1): 
            c=sphere('cup',(sx*.135,0,0),.048,rd,hd,3,(.6,1,1.15))
    else: sphere('hair',(0,-.022,.018),.124,hair[n],hd,4,(.95,.97,1.08))
    if n==0:   # santa hat
        lathe('band',[(.10,.045),(.142,.05),(.152,.075),(.142,.105),(.10,.105)],30,wh,hd)
        pts=[(0,0,.09,.128),(.01,-.01,.16,.115),(.04,-.03,.23,.085),(.10,-.05,.275,.055),(.165,-.06,.25,.032),(.20,-.06,.19,.02)]
        its=[];q=spline(pts,6);blobs('hat',[((a,b,c),(d,d,d),None) for a,b,c,d in q],rd if False else clo[0],hd,3);sphere('pom',(.205,-.06,.165),.042,wh,hd,3)
    if n in(2,3):
        m=clo[0] if n==2 else clo[1]
        if 1:
            lathe('bean',spline([(.128,.03),(.138,.05),(.136,.12),(.10,.19),(0,.215)],5),30,m,hd);lathe('bb',[(.12,.02),(.147,.025),(.15,.07),(.13,.08)],30,wh,hd);sphere('pom',(0,0,.245),.05,wh,hd,3)
    arms=[]
    for sx in(-1,1):
        u=limb(clo[n],.075,.062,.27);f=limb(clo[n],.062,.05,.24);ha=sphere('hand',(0,0,0),.05,skin[n],None,3,(.85,.85,1.15));arms.append((sx,u,f,ha))
    b=None
    bp=bpy.data.objects.new('bp',None);bpy.context.collection.objects.link(bp)
    e,_=bottle(drops=120,seed=n,capped=False,level=1.7-.12*n,seg=36,frost=False);e.parent=bp;e.scale=(.125,)*3;e.location=(0,0,-.05);bp.rotation_mode='QUATERNION'
    P.append((r,hd,x,arms,bp,rng.uniform(-.05,.05),n))
light('warm',(-1.5,-2.5,3.6),(0,.5,1),1.6,120,(1,.62,.32));light('tree',(-2.6,1.9,1.9),(-.5,.2,1.2),1.2,110,(1,.55,.2));light('right',(3.6,2.4,2.4),(0,.2,1.2),1,110,(1,.5,.25));light('tvl',(0,3.7,1.95),(0,0,1.2),2.8,95,(.62,.75,1),1.5)
k=cam(33,4)
def ss(x): x=max(0,min(1,x));return x*x*(3-2*x)
def f(i): # 0..71 ; goal on tv at frame 8
    im.image=bpy.data.images.load(D+'fr/tv/%04d.jpg'%min(407,352+i),check_existing=True)
    t=i/24
    for r,hd,x,arms,bp,o,n in P:
        g=ss((t-.36-.05*((n*2)%4))/.34);ph=t-.7-.06*n
        bob=abs(math.sin(math.pi*2*t+n*.5))*.075*g
        r.location=(x+.03*math.sin(t*3+n),.38,.52+.15*g+bob);r.rotation_euler=(.0-.10*g,.05*math.sin(t*6.28+n*1.7)*g,0);hd.rotation_euler=(.06+.12*g,.12*math.sin(t*6.28+n)*g,.1*math.sin(t*2+n))
        base=Matrix.Translation(r.location)@r.rotation_euler.to_matrix().to_4x4()
        for sx,u,fo,ha in arms:
            S=base@Vector((sx*.205,0,.50));hold=(sx==(1 if n%2==0 else -1))
            rest=base@Vector((sx*.26,.30,.22+(.12 if hold else 0)))
            up=base@Vector((sx*(.30+.05*math.sin(t*6.28+n)),.06,1.02+.03*math.sin(t*12.56+n+sx)));q=ss((t-.33-.05*((n*2)%4))/.30)
            H=rest.lerp(up,q)+Vector((sx*.16,-.05,0))*math.sin(q*math.pi)
            d=H-S;L=min(d.length,.505);H=S+d.normalized()*L;a=(.27**2-.24**2+L*L)/(2*L);hh=math.sqrt(max(0,.27**2-a*a));dn=d.normalized()
            pole=Vector((sx*1,-.1,-.4));pole=(pole-dn*pole.dot(dn)).normalized();E=S+dn*a+pole*hh
            aim(u,S,E);aim(fo,E,H);hp=H+(H-E).normalized()*.05;ha.location=hp
            if hold:
                bp.location=hp;tilt=Vector((sx*.25*math.sin(t*6.28+n)+.0,.15,1)).normalized();bp.rotation_quaternion=tilt.to_track_quat('Z','Y')
    p=t/3;look(k,(.35-.45*p,-3.55+.55*ss(p),1.72-.05*p),(0,1.6,1.52),4.0-.45*p)
fr=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(72)
go('fr/fr/%04d.png',fr,f)
