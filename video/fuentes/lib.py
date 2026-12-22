import bpy,math,random,sys,time,os
from mathutils import Vector,Matrix,Euler
D='/tmp/claude-0/s/788152397442/scratchpad/'
def reset(w=1280,h=720,spp=40):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.04
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.denoising_quality='BALANCED'
    try: c.denoising_prefilter='FAST'
    except: pass
    c.max_bounces=10;c.diffuse_bounces=2;c.glossy_bounces=4;c.transmission_bounces=10;c.transparent_max_bounces=8
    c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;c.sample_clamp_direct=20
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.fps=24;s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'
    s.render.image_settings.file_format='PNG'
    wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True
    return s
def world(col,st):
    b=bpy.context.scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=st
def mat(n,col=(.8,.8,.8),rough=.5,metal=0,trans=0,ior=1.45,emit=0,ecol=None,coat=0,sheen=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal
    I['Transmission Weight'].default_value=trans;I['IOR'].default_value=ior;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.05
    I['Sheen Weight'].default_value=sheen
    if emit: I['Emission Color'].default_value=(*(ecol or col),1);I['Emission Strength'].default_value=emit
    return m
def img(m,path,sock='Base Color',emit=None):
    t=m.node_tree;n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(path)
    t.links.new(n.outputs[0],t.nodes['Principled BSDF'].inputs[sock]);return n
def bump(m,scale,strength,dist=.02):
    t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4
    c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],n.inputs['Vector'])
    b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=dist
    t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
def obj(name,v,f,m=None,smooth=True,parent=None,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv:
        u=me.uv_layers.new()
        for l in me.loops: pass
        k=0
        for p in me.polygons:
            for li,c in zip(p.loop_indices,uv[p.index]): u.data[li].uv=c
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    if parent: o.parent=parent
    return o
def spline(P,n=8):
    out=[]
    for i in range(len(P)-1):
        p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,len(P)-1)]
        for k in range(n):
            t=k/n;out.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)))
    return out+[P[-1]]
def lathe(name,prof,seg,m,parent=None,rf=None,uvrange=None):
    v=[];f=[];uv=[]
    for (r,z) in prof:
        for s in range(seg):
            a=2*math.pi*s/seg;R=max(r,1e-4)*(rf(a,z) if rf else 1);v.append((R*math.cos(a),R*math.sin(a),z))
    N=len(prof)
    for i in range(N-1):
        for s in range(seg):
            t=(s+1)%seg;f.append((i*seg+s,i*seg+t,(i+1)*seg+t,(i+1)*seg+s))
            if uvrange:
                a,b=i/(N-1),(i+1)/(N-1);uv.append([(s/seg,a),((s+1)/seg,a),((s+1)/seg,b),(s/seg,b)])
    return obj(name,v,f,m,True,parent,uv if uvrange else None)
def sphere(name,loc,r,m,parent=None,sub=3,scale=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r,location=loc);o=bpy.context.object;o.name=name
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if m:o.data.materials.append(m)
    if scale:o.scale=scale
    if parent:o.parent=parent
    return o
ICO=None
def blobs(name,items,m,parent=None,sub=1):
    """items: (pos, scale(vec3), rot matrix or None) merged mesh"""
    import bmesh
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1);bv=[x.co.copy() for x in bm.verts];bf=[[q.index for q in x.verts] for x in bm.faces];bm.free()
    v=[];f=[]
    for p,s,R in items:
        o=len(v)
        for c in bv:
            q=Vector((c.x*s[0],c.y*s[1],c.z*s[2]))
            if R:q=R@q
            v.append(tuple(q+Vector(p)))
        f+=[[i+o for i in x] for x in bf]
    return obj(name,v,f,m,True,parent)
def light(name,loc,target,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new(name,'AREA');l.size=size;l.energy=power;l.color=col
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new(name,l);bpy.context.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def cam(lens=50,fstop=2.8):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o
    c.lens=lens;c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.clip_start=.01;return o
def look(c,loc,tgt,focus=None,roll=0):
    c.location=loc;d=Vector(tgt)-Vector(loc);q=d.to_track_quat('-Z','Y');c.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
    c.data.dof.focus_distance=focus or d.length
P=spline([(0,.05),(.2,.03),(.29,0),(.345,.03),(.365,.11),(.352,.3),(.345,.46),(.362,.58),(.365,.66),(.365,1.2),(.36,1.3),(.325,1.45),(.25,1.65),(.185,1.83),(.15,2.0),(.135,2.15),(.133,2.24)],6)
def rad(z):
    for (a,b),(c,d) in zip(P,P[1:]):
        if b<=z<=d and a>.2 or (b<=z<=d and z>.5): return a+(c-a)*(z-b)/max(d-b,1e-6)
    return .36
def bottle(loc=(0,0,0),drops=1800,seed=1,capped=True,rotz=0,level=1.98,seg=128,frost=True):
    rng=random.Random(seed)
    e=bpy.data.objects.new('bottle',None);bpy.context.collection.objects.link(e);e.location=loc;e.rotation_euler=(0,0,rotz)
    glass=bpy.data.materials.get('glass') or mat('glass',(.95,1,.97),.0,0,1,1.45)
    liq=bpy.data.materials.get('liq')
    if not liq:
        liq=mat('liq',(.30,.055,.012),0,0,1,1.34)
        n=liq.node_tree;va=n.nodes.new('ShaderNodeVolumeAbsorption');va.inputs[0].default_value=(.62,.2,.05,1);va.inputs[1].default_value=26
        n.links.new(va.outputs[0],[x for x in n.nodes if x.type=='OUTPUT_MATERIAL'][0].inputs['Volume'])
        liq.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(1,.8,.6,1)
    rf=lambda a,z:1+.012*math.cos(18*a)*max(0,min(1,(z-.12)/.08,(.5-z)/.08))+.012*math.cos(18*a)*max(0,min(1,(z-1.36)/.1,(1.8-z)/.15))
    lip=[(.133,2.24),(.158,2.26),(.16,2.30),(.15,2.325),(.14,2.33),(.142,2.38),(.135,2.4),(.115,2.4),(.105,2.38)]
    inner=[(max(r-.03,0),max(z,.09)) for r,z in P][::-1]
    lathe('glass',P+lip[1:]+[(.103,2.24)]+inner[1:],seg,glass,e,rf)
    lp=[(max(r-.027,0),max(z,.085)) for r,z in P if z<level]
    r=lp[-1][0];lp+=[(r,level),(r*.9,level-.006),(r*.5,level-.008),(0,level-.008)]
    lathe('liquid',lp,seg,liq,e,rf)
    lab=bpy.data.materials.get('label')
    if not lab:
        lab=mat('label',rough=.32,coat=.6);img(lab,D+'tex/label.png')
    zs=[.60+(1.235-.60)*i/16 for i in range(17)]
    lathe('label',[(rad(z)+.004,z) for z in zs],seg,lab,e,None,True)
    dm=bpy.data.materials.get('drop') or mat('drop',(1,1,1),0,0,1,1.33)
    ld=bpy.data.materials.get('ldrop')
    if not ld:
        ld=bpy.data.materials.new('ldrop');ld.use_nodes=True;t=ld.node_tree;t.nodes.clear();N=t.nodes.new
        fr=N('ShaderNodeLayerWeight');fr.inputs[0].default_value=.35;tr=N('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.93,.93,.93,1);gl=N('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.04
        mx=N('ShaderNodeMixShader');o=N('ShaderNodeOutputMaterial');t.links.new(fr.outputs['Fresnel'],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(gl.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
    its=[];lits=[]
    for i in range(drops):
        z=rng.uniform(.06,2.2);a=rng.uniform(0,2*math.pi);R=rad(z)*rf(a,z)
        s=min(.021,.0035*math.exp(rng.gauss(.35,.55)))
        if .6<z<1.235: s*=.8;R+=.004
        if R<.2:s*=.75
        el=1+max(0,rng.gauss(0,.35))
        M=Matrix.Rotation(a,3,'Z')
        (lits if .59<z<1.245 else its).append(((R*math.cos(a),R*math.sin(a),z),(s*.5,s,s*el),M))
    if its: blobs('drops',its,dm,e,2);blobs('ldrops',lits,ld,e,2)
    if frost:
        fm=bpy.data.materials.get('bub') or mat('bub',(1,.85,.65),.1,0,0,emit=.25,ecol=(1,.6,.3))
        its=[]
        for i in range(260):
            z=rng.uniform(.1,level);a=rng.uniform(0,6.283);R=rad(z)-.033;s=rng.uniform(.002,.0055);its.append(((R*math.cos(a),R*math.sin(a),z),(s,s,s),None))
        for i in range(120):
            a=rng.uniform(0,6.283);R=rng.uniform(.8,1)*(r-.004);s=rng.uniform(.004,.009);its.append(((R*math.cos(a),R*math.sin(a),level-.003),(s,s,s),None))
        blobs('bubbles',its,fm,e,1)
    cp=cap(e) if capped else None
    return e,cp
def cap(parent=None):
    red=bpy.data.materials.get('capred') or mat('capred',(.62,.006,.012),.22,.35,coat=1)
    gold=bpy.data.materials.get('gold') or mat('gold',(1,.62,.2),.22,1)
    rf=lambda a,z:1+.05*math.cos(21*a)*max(0,min(1,(2.375-z)/.07))
    pr=[(0,2.425),(.09,2.424),(.125,2.418),(.146,2.402),(.158,2.375),(.166,2.34),(.178,2.295),(.172,2.293),(.158,2.34),(.15,2.37),(.13,2.40),(0,2.408)]
    c=lathe('cap',pr[::-1],168,red,parent,rf)
    v=[(0,0,2.433)];n=8
    for i in range(16):
        a=i*math.pi/8+math.pi/8;R=.085 if i%4==0 else (.045 if i%2==0 else .02);v.append((R*math.cos(a),R*math.sin(a),2.4275))
    st=obj('star',v,[(0,i+1,(i+1)%16+1) for i in range(16)],gold,False,c)
    return c
def pine(loc,rot,length=1.2,seed=0,dens=420,m=None,snow=True,berries=True):
    rng=random.Random(seed);m=m or bpy.data.materials.get('pine') or mat('pine',(.015,.085,.03),.45)
    sn=bpy.data.materials.get('snowm') or mat('snowm',(.9,.93,1),.7)
    v=[];f=[];sv=[]
    def needle(p,d,l,w):
        d=d.normalized();u=d.orthogonal().normalized();w2=d.cross(u);o=len(v)
        for k in range(3):
            a=k*2.094;v.append(tuple(p+(u*math.cos(a)+w2*math.sin(a))*w))
        v.append(tuple(p+d*l));f.extend([(o,o+1,o+3),(o+1,o+2,o+3),(o+2,o,o+3)])
    def branch(p,d,l,n):
        needle(p,d,l,.012)
        for i in range(n):
            t=rng.random()**.9;q=p+d*l*t;a=rng.uniform(0,6.283);u=d.orthogonal().normalized();w=d.cross(u)
            nd=(d*.75+(u*math.cos(a)+w*math.sin(a))*.8);needle(q,nd,rng.uniform(.09,.15),.0035)
            if snow and rng.random()<.05: sv.append((tuple(q+Vector((0,0,.03))),(rng.uniform(.015,.045),rng.uniform(.015,.045),.014),None))
    X=Vector((1,0,0));branch(Vector((0,0,0)),X,length,dens)
    for i in range(7):
        t=.12+i*.11;s=1 if i%2 else -1;d=Vector((.75,s*.65,rng.uniform(-.1,.15))).normalized();branch(X*length*t,d,length*(.62-.45*t),int(dens*.45))
    o=obj('pine',v,f,m,False);o.location=loc;o.rotation_euler=rot
    if sv: blobs('ps',sv,sn,o,1)
    return o
def backdrop(y=6,z=1.6,w=14,strength=.55,path='tex/bokeh.png'):
    m=bpy.data.materials.new('bd');m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(D+path);e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=strength
    o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);h=w*9/16
    return obj('bd',[(-w/2,y,z-h/2),(w/2,y,z-h/2),(w/2,y,z+h/2),(-w/2,y,z+h/2)],[(0,1,2,3)],m,False,None,[[(0,0),(1,0),(1,1),(0,1)]])
def snowground(seed=0,size=5,z=0,res=90,flat=.55):
    from mathutils import noise
    m=mat('snowg',(.88,.91,1),.55);bump(m,60,.35,.01)
    v=[];f=[]
    for j in range(res+1):
        for i in range(res+1):
            x=(i/res-.5)*2*size;y=(j/res-.5)*2*size;d=math.hypot(x,y);k=max(0,min(1,(d-flat)/.8))
            v.append((x,y,z+k*(.12*noise.noise((x*1.1,y*1.1,seed))+.03*noise.noise((x*4,y*4,seed)))+(.004*noise.noise((x*20,y*20,1)))))
    for j in range(res):
        for i in range(res):a=j*(res+1)+i;f.append((a,a+1,a+res+2,a+res+1))
    return obj('snow',v,f,m)
def ornament(loc,r,m):
    g=bpy.data.materials.get('gold') or mat('gold',(1,.62,.2),.22,1)
    o=sphere('orn',loc,r,m,sub=5);c=lathe('oc',[(0,1.12),(.18,1.12),(.18,.96),(0,.96)][::-1],24,g,o);c.scale=(r,)*3;return o
def go(path,frames=None,fn=None):
    s=bpy.context.scene
    for i in (frames or [0]):
        p=D+(path%i if '%' in path else path)
        if os.path.exists(p):continue
        t=time.time()
        if fn:fn(i)
        s.render.filepath=p;bpy.ops.render.render(write_still=True);print('FR',p,round(time.time()-t,1),flush=True)
