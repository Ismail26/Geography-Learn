"""Spectra: a prism bench with a leaf and a detector, and one satellite pixel of ground filling with plants. python land17.py W H SPP OUT scene:value ..."""
import sys
A17=sys.argv[1:];sys.argv=['x']
from land15 import *
ARG=A17
def bench(v,**k):
    s=Scene(el=30,az=-120,clouds=0,sunk=.001,**k);studio(s,(10,14,20),None,420,(0,0,.4));s.sc.world.node_tree.nodes['Background'].inputs[1].default_value=.12
    tb=org('tb',(30,34,40),(46,52,60),2.,.62,.04);bpy.ops.mesh.primitive_plane_add(size=40,location=(0,4,0));bpy.context.object.data.materials.append(tb)
    # small threaded holes of an optical bench
    hm=org('hm',(4,5,7),(8,9,12),2.,.6,0)
    for x in np.arange(-6,6.1,.8):
        for y in np.arange(-3.6,6,.8):
            bpy.ops.mesh.primitive_circle_add(radius=.055,fill_type='NGON',location=(x,y,.004),vertices=14);bpy.context.object.data.materials.append(hm)
    g=bpy.data.materials.new('gl');p=nt(g).nodes['Principled BSDF'];p.inputs['Transmission Weight'].default_value=1;p.inputs['Roughness'].default_value=.0;p.inputs['IOR'].default_value=1.52;p.inputs['Base Color'].default_value=(.93,.98,1,1)
    a=.98;V=[(a*math.cos(t),a*math.sin(t),z) for z in(.03,1.25) for t in(math.pi/2,math.pi/2+2.0944,math.pi/2+4.18879)];o=pmesh(s,'prism',V,[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],(230,245,255),smooth=False,loc=(0,0,0));o.location=(-.35,.1,0);o.data.materials[0]=g;m=o.modifiers.new('b','BEVEL');m.width=.03;m.segments=3
    mt=org('mt',(52,56,64),(78,84,92),4.,.35,.05)
    def bx(x,y,z,a,b,c,m):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(a,b,c);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);q=o.modifiers.new('b','BEVEL');q.width=.04;q.segments=3;o.data.materials.append(m);return o
    bx(-2.15,-.02,.62,.10,.56,1.24,mt);bx(-2.15,.74,.62,.10,.56,1.24,mt);bx(-2.15,.36,1.05,.10,.24,.38,mt);bx(-2.15,.36,.16,.10,.24,.32,mt)
    q_=math.radians(48);nx,ny=-math.cos(q_),-math.sin(q_)
    for off,a_,b_,c_,zz,mm in((0,.42,4.3,1.3,.65,mt),(.24,.08,4.0,.72,.68,org('dk',(8,10,14),(14,16,22),3.,.25,.02))):
        o=bx(3.55+nx*off,1.15+ny*off,zz,a_,b_,c_,mm);o.rotation_euler=(0,0,q_)
    onleaf(s,'leaf1',.8,0,-4.35,.35,.30,1.30,-.10,.10,-.55,1);cyl(s,-4.35,.42,0,.42,.05,(150,156,162),.3,.8);cyl(s,-4.35,.42,0,.06,.36,(60,64,72),.4,.6);bx(-4.35,.36,.40,.14,.16,.16,mt)
    for loc,E,sz in(((-6.5,-3.5,4.5),260,1.2),((1,6,6),380,5)):
        l=bpy.data.lights.new('b','AREA');l.energy=E;l.size=sz;o=bpy.data.objects.new('b',l);o.location=loc;o.rotation_euler=(mathutils.Vector((-3.6,0,.8))-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler();s.sc.collection.objects.link(o)
    s.sc.cycles.transmission_bounces=8;s.cam((0,-10.6,7.0),(0,-.75,-.4),50);s.RK=dict(mist=(900,1000),hazemax=0,ex=.55,sat=1.05);return s
def plot(v,**k):
    """seen from straight above; the square pixel spans x -5.6..-.0, y -2.8..2.8"""
    s=Scene(el=52,az=-60,clouds=0,sunk=1.9,**k);X,Y=s.grid(-9,9,-6,6,1500,1000);h=(fbm(X*2.2,Y*2.2,6)-.5)*.16;n=(fbm(X*1.1+3,Y*1.1,6)-.5);col=lin((156,118,80))*(.70+.55*fbm(X*2.4,Y*2.4,6))[...,None];s.land(h,col,fine=9,bump=1.6);G=lookup(h,s.g);r=np.random.default_rng(3)
    for i in range(130):boulder(s,r.uniform(-8,8),r.uniform(-5,5),.02,r.uniform(.03,.11),(168,150,128),i,.7)
    T=[tuft(f'pl{j}',a,16,1.,.05,.8,j) for j,a in enumerate((((84,138,46),(108,156,58)),((72,124,42),(122,158,66)),((92,144,50),(134,164,72))))];x=r.uniform(-8.6,8.6,17000);y=r.uniform(-5.4,5.4,17000);f=fbm(x*.9+11,y*.9+4,4)+r.normal(0,.012,len(x));inp=(x>-5.6)&(x<0)&(np.abs(y)<2.8);t=np.quantile(f[inp],1-v) if 0<v<1 else (9 if v<=0 else -9);ok=f>t;s.scatter(T,np.stack([x,y,G(x,y)],1)[ok],r.uniform(.24,.42,ok.sum()),seed=2) if ok.any() else None
    s.cam((0,0,40),(0,.01,0),40);s.sc.camera.rotation_euler=(0,0,0);c=s.sc.camera.data;c.type='ORTHO';c.ortho_scale=12.;s.RK=dict(mist=(900,1000),hazemax=0,ex=.30);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(fn,**getattr(q,'RK',{}));print('ok',a,flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
