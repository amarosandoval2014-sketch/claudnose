from hero import *
s=reset(1280,720,18);world((.05,.02,.02),.6);backdrop(6,1.4,14,.75)
kn=[mat('kr',(.55,.012,.02),.9,sheen=.6),mat('kw',(.85,.80,.70),.9,sheen=.6),mat('kg',(.03,.20,.09),.9,sheen=.6)]
sl=[mat('s1',(.80,.76,.68),.95,sheen=.5),mat('s2',(.05,.16,.10),.95,sheen=.5),mat('s3',(.45,.02,.03),.95,sheen=.5)]
for m in kn+sl:
    t=m.node_tree;w=t.nodes.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction='Z';w.inputs['Scale'].default_value=9;w.inputs['Distortion'].default_value=2.5;w.inputs['Detail'].default_value=2;w.inputs['Detail Scale'].default_value=5
    c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],w.inputs['Vector']);b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.55;b.inputs['Distance'].default_value=.03;t.links.new(w.outputs[1],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
def tube(name,a,b,r1,r2,m,par):
    a=Vector(a);b=Vector(b);n=14;pr=[]
    L=(b-a).length
    for i in range(n+1): pr.append((r1*math.sin(i/n*math.pi/2),-r1*math.cos(i/n*math.pi/2)))
    for i in range(n+1): pr.append((r2*math.cos(i/n*math.pi/2),L+r2*math.sin(i/n*math.pi/2)))
    o=lathe(name,pr,40,m,par);o.location=a;o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y');return o
bs=[]
for i,(sd,rz) in enumerate([(1,-8),(-1,8)]):
    e,_=bottle(drops=1500,seed=i+3,capped=False,rotz=0,level=1.9,seg=96)
    r=bpy.data.objects.new('piv',None);bpy.context.collection.objects.link(r);e.parent=r;e.rotation_euler=(0,0,math.radians(180+rz))
    side=-1 if sd==1 else 1
    # mitten: stacked fat fingers block around bottle front, palm behind, thumb
    bpy.ops.mesh.primitive_torus_add(major_radius=.43,minor_radius=.135,major_segments=72,minor_segments=24,location=(0,0,.30));t=bpy.context.object;t.scale=(1,1,1.95);t.data.materials.append(kn[i]);t.parent=r;t.data.polygons.foreach_set('use_smooth',[True]*len(t.data.polygons))
    sphere('palm',(side*.40,.10,.28),.33,kn[i],r,4,(.85,1,1.0))
    tube('thumb',(side*.42,-.24,.30),(side*.05,-.50,.50),.13,.105,kn[i],r)
    d=Vector((side*.75,.25,-.75)) if sd else Vector((.35,.3,-1)); a=Vector((side*.52,.14,.12))
    tube('cuff',a+d*.10,a+d*.42,.27,.29,kn[(i+1)%3],r);tube('slv',a+d*.45,a+d*2.4,.33,.46,sl[i],r)
    bs.append((r,sd))
light('rimL',(-3,2.4,3.2),(0,0,1.2),1,330,(1,.55,.22),2.4);light('rimR',(3,2.2,3),(0,0,1.2),1,300,(1,.62,.3),2.4)
light('key',(-2,-4.2,3.4),(0,0,1),1.6,230,(1,.9,.78),2);light('fill',(3,-3.6,1.2),(0,0,1),.8,70,(.8,.88,1),2.4)
spr=mat('spr',(1,.9,.78),0,0,1,1.33,emit=.06,ecol=(1,.7,.4));rng=random.Random(5)
parts=[(Vector((rng.gauss(0,.75),rng.gauss(-.25,.6),rng.uniform(.6,2.1))),rng.uniform(.004,.013),rng.uniform(-.25,.25)) for _ in range(420)]
k=cam(52,2.4);dyn=[]
def f(i): # 24fps frame, clink at 24
    global dyn
    for o in dyn: m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m)
    dyn=[];t=(i-24)/24
    if t<0: u=min(1,1+t/1.0);g=1-u**2.4
    else: g=.05*math.exp(-t*2.5)*math.sin(min(t*7,math.pi))+.012*(1-math.exp(-t))
    for r,sd in bs:
        if sd: r.location=(-sd*(.552+1.5*g),0,-.05-.45*g+.02*math.sin(i*.13+sd));r.rotation_euler=(0,sd*math.radians(10-7*g),0)
        else: r.location=(.0,.62+.55*g,.22-.95*g+.02*math.sin(i*.12));r.rotation_euler=(math.radians(5*(1-g)),0,0)
    if t>0:
        its=[]
        for v,rr,x in parts:
            P=Vector((x,-.05,2.32))+v*((1-math.exp(-1.7*t))/1.7*1.5)+Vector((0,0,-1.3*t*t));V=v*math.exp(-1.7*t)*1.5-Vector((0,0,2.6*t))
            its.append((P,(rr,rr,rr*(1+.6*V.length)),V.to_track_quat('Z','Y').to_matrix()))
        dyn.append(blobs('sp',its,spr,None,2))
    p=i/72;look(k,(-.35+.7*p,-7.0+.8*p,1.45),(0,0,1.36),6.6-.8*p)
fr=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else sorted(set(range(0,72,2))|set(range(26)))
go('fr/cl/%04d.png',fr,f)
