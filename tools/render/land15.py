"""Image quality: things as long as a light wave, sand and grass under cloud or sun, a field spectrometer, forested hills with and without slope shading. python land15.py W H SPP OUT scene:value ..."""
import sys
A15=sys.argv[1:];sys.argv=['x']
from land14 import *
ARG=A15
import mathutils
def studio(s,bg,fg,key=900,look=(0,0,0)):
    sc=s.sc;w=bpy.data.worlds.new('d');sc.world=w;t=nt(w);t.nodes['Background'].inputs[0].default_value=(*lin(bg),1);t.nodes['Background'].inputs[1].default_value=.5
    for o in list(bpy.data.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o)
    for loc,E,sz,c in(((-6,-8,9),key,4,(1,.96,.9)),((8,-4,3),key*.35,3,(.75,.86,1)),((2,5,7),key*.7,3,(1,1,1))):
        l=bpy.data.lights.new('a','AREA');l.energy=E;l.size=sz;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(mathutils.Vector(look)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
    if fg:
        bpy.ops.mesh.primitive_plane_add(size=60,location=(0,14,0),rotation=(math.pi/2,0,0));o=bpy.context.object;m=bpy.data.materials.new('bk');t=nt(m);N,L=t.nodes,t.links;co=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=2;L.new(co.outputs['Object'],n.inputs[0]) if 0 else L.new(co.outputs['Generated'],n.inputs[0]);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[1].position=.66;r.color_ramp.elements[0].color=(*lin(bg),1);r.color_ramp.elements[1].color=(*lin(fg),1);L.new(n.outputs[0],r.inputs[0]);e=N.new('ShaderNodeEmission');L.new(r.outputs[0],e.inputs[0]);L.new(e.outputs[0],N['Material Output'].inputs[0]);o.data.materials.append(m)
def ortho(s,pos,look,w=6.4):s.cam(pos,look,40);c=s.sc.camera.data;c.type='ORTHO';c.ortho_scale=w;s.RK=dict(mist=(900,1000),hazemax=0,ex=.1,sat=1.08)
def org(name,a,b,sc_=5,rough=.45,bmp=.3,sss=.0):
    m=bpy.data.materials.new(name);t=nt(m);N,L=t.nodes,t.links;p=N['Principled BSDF'];co=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc_;n.inputs['Detail'].default_value=8;L.new(co.outputs['Object'],n.inputs[0]);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.68;r.color_ramp.elements[0].color=(*lin(a),1);r.color_ramp.elements[1].color=(*lin(b),1);L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bmp;bu.inputs['Distance'].default_value=.06;L.new(n.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal'])
    if sss:p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(.3,.12,.08)
    return m
def sph(x,y,z,r,m,sub=5):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r,location=(x,y,z),subdivisions=sub);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);return o
OZ=-.75
def germ(v,**k):
    s=Scene(el=30,az=-120,clouds=0,sunk=.001,**k);studio(s,(20,14,40),(74,34,92));b=org('vb',(120,54,120),(196,110,170),9,.55,.5,.2);k_=org('vk',(214,84,64),(255,160,110),9,.5,.3,.2)
    def one(x,y,z,R,sd):
        sph(x,y,z,R,b);r=np.random.default_rng(sd);n=60;i=np.arange(n)+.5;ph=np.arccos(1-2*i/n);th=math.pi*(1+5**.5)*i+sd
        for a,p in zip(th,ph):
            d=np.array([math.cos(a)*math.sin(p),math.sin(a)*math.sin(p),math.cos(p)]);c=np.array([x,y,z]);A,B=c+d*R*.96,c+d*R*1.32;tube(s,[A,(A+B)/2,B],R*.035,R*.05,(230,130,96),.5);sph(*(c+d*R*1.36),R*.10,k_,2)
    one(0,0,OZ,.44,1);one(-2.5,5,-1.2,.44,2);one(2.6,7,-.2,.44,3);one(1.7,3,-1.65,.44,5);ortho(s,(0,-14,OZ*.0),(0,0,0));return s
def microbe(v,**k):
    s=Scene(el=30,az=-120,clouds=0,sunk=.001,**k);studio(s,(10,40,44),(26,96,86));m=org('mb',(94,150,60),(178,214,96),4,.42,.35,.35);r=np.random.default_rng(3)
    def rod(x,y,z,L_,R,a,sd):
        q=mathutils.Matrix.Translation((x,y,z))@mathutils.Matrix.Rotation(a,4,'Y');st=[];n=40
        for t in np.linspace(-1,1,60):
            u=t*L_/2;c_=max(0,abs(u)-(L_/2-R));w=math.sqrt(max(0,R*R-c_*c_))+.002;w*=1+.02*math.sin(t*9+sd);st.append([tuple(q@mathutils.Vector((u,w*math.cos(b),w*math.sin(b)+.05*math.sin(t*2.4+sd)))) for b in np.linspace(0,6.283,n+1)[:-1]])
        o=loft(s,'rod',st,(120,170,80));o.data.materials[0]=m
        for j in range(4):
            P=[tuple(q@mathutils.Vector((L_/2*.9+f*2.2,.12*math.sin(j)+.1*math.sin(f*9+j*2),(j-1.5)*.11+.16*f*math.sin(f*14+j*1.7)))) for f in np.linspace(0,1,40)];tube(s,P,.018,.010,(196,222,150),.5)
        for j in range(46):
            a_,u=r.uniform(0,6.28),r.uniform(-.42,.42)*L_;d=mathutils.Vector((r.normal(0,.2),math.cos(a_),math.sin(a_)));p0=mathutils.Vector((u,math.cos(a_)*R,math.sin(a_)*R));tube(s,[tuple(q@(p0+d*h_+mathutils.Vector((0,0,.03*math.sin(h_*20+j))))) for h_ in(-.03,.08,.17,.25)],.008,.005,(196,222,150),.5)
    rod(0,0,OZ,3.0,.52,.06,1);rod(-3.3,5,.9,3.,.5,.7,2);rod(3.2,7,-1.7,3.,.5,-.5,4);ortho(s,(0,-14,0),(0,0,0));return s
def hair(v,**k):
    s=Scene(el=30,az=-120,clouds=0,sunk=.001,**k);studio(s,(26,22,20),(70,58,50),1100);n=520;st=[];r=np.random.default_rng(2)
    U,A=np.meshgrid(np.linspace(-4.2,4.2,1100),np.linspace(0,2*np.pi,n,endpoint=False),indexing='ij');jag=(fbm(A*5,U*.6,4)-.5)*.9+(fbm(np.cos(A)*3+9,np.sin(A)*3,3)-.5)*1.2;ph=U*3.4+jag*1.1;f=ph-np.floor(ph);R=1.40-.030*f+.012*(fbm(A*14,U*7,4)-.5);q=mathutils.Matrix.Translation((0,0,-.2))@mathutils.Matrix.Rotation(.0,4,'Y');P=np.stack([R*np.cos(A),R*np.sin(A),U],-1);i=np.arange(1100*n).reshape(1100,n);F=np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4);me=bpy.data.meshes.new('hair');me.from_pydata(P.reshape(-1,3).tolist(),[],F.tolist());me.shade_smooth();o=bpy.data.objects.new('hair',me);me.materials.append(org('hm',(112,64,34),(176,116,68),2.5,.42,.12));s.sc.collection.objects.link(o);ortho(s,(0,-14,0),(0,0,0));return s
def apple(v,**k):
    s=Scene(el=30,az=-120,clouds=0,sunk=.001,**k);studio(s,(58,50,44),(120,106,92),1150,(0,0,-1));m=org('ap',(150,18,20),(206,48,34),1.6,.22,.02,.12);t=m.node_tree;N,L=t.nodes,t.links;p=N['Principled BSDF'];p.inputs['Coat Weight'].default_value=.5
    n=96;V=[];F=[]
    for i in range(80):
        a=i/79*math.pi;R=1.0*math.sin(a)*(1+.13*math.cos(a));z=.94*math.cos(a)-.40*math.exp(-(a/.46)**2)+.22*math.exp(-((math.pi-a)/.40)**2)-.06*math.sin(a)**2
        for j in range(n):b=j/n*6.283;V.append((R*math.cos(b)*(1+.022*math.cos(5*b)*(a>1.7)),R*math.sin(b)*(1+.022*math.cos(5*b)*(a>1.7)),z*1.10-1.12))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(79) for j in range(n)];o=pmesh(s,'apple',V,F,(180,30,30));o.data.materials[0]=m;tube(s,[(0,0,-.62),(.03,0,-.32),(.13,0,.02)],.030,.045,(86,58,34));f=onleaf(s,'lf1',.6,0,.05,-.02,-.36,.62,-.5,1.0,.15,2,160,120)
    wd=org('wt',(108,70,40),(156,108,66),1.2,.5,.12);nd=wd.node_tree;mp=nd.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.25,4,4);tn=[q for q in nd.nodes if q.type=='TEX_NOISE'][0];co=[q for q in nd.nodes if q.type=='TEX_COORD'][0];nd.links.new(co.outputs['Object'],mp.inputs[0]);nd.links.new(mp.outputs[0],tn.inputs[0]);bpy.ops.mesh.primitive_cube_add(size=1,location=(0,3,-2.07));o=bpy.context.object;o.scale=(30,12,.2);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(wd);ortho(s,(0,-14,2.2),(0,0,-.05));return s
def dims(s,f,grey=0):
    """turn the sky down for a dull day"""
    for q in s.sc.world.node_tree.nodes:
        if q.type=='BACKGROUND':q.inputs[1].default_value*=f
        if q.type=='HUE_SAT' and grey:q.inputs['Saturation'].default_value*=1-grey
def beach(v,**k):
    i=round(v*2);s=Scene(el=46,az=-128,clouds=(2.2,1.1,.35)[i],sunk=(.02,.45,1.8)[i],**k);dims(s,(.36,.60,.95)[i],(.75,.4,0)[i]);X,Y=s.grid(-60,60,-16,130,1500,1800);q=(fbm(X*.10,Y*.10,6)-.5)*2;ed=X-(.4+q*1.6+.10*Y);h=.6+q*.25+sm(20,34,Y+q*4)*-3.;rp=np.sin((Y*1.0+X*.35+q*3+.8*fbm(X*.5,Y*.5,3))*6.5);h=h+np.where(ed<0,.035*rp,.10*sm(0,1.5,ed))+fbm(X*2,Y*2,4)*.03;col=lin((206,172,118))*(.80+.25*fbm(X*.9,Y*.9,6)+.05*rp)[...,None];col=bl(col,green(X,Y,(70,108,38),(96,128,50)),sm(-.25,.25,ed+(fbm(X*2,Y*2,4)-.5)*1.4)*sm(24,19,Y+q*3));col=bl(col,lin((168,142,104)),sm(.2,-.05,h));s.land(h,col,fine=9,bump=.8);s.water(h,-.05,deep=(14,74,96),shal=(90,160,156),k=1.,wave=.4,ws=1.2);G=lookup(h,s.g);r=np.random.default_rng(3);T=[tuft(f'bt{j}',a,11,1.,.022,.5,j) for j,a in enumerate((((84,132,44),(110,146,56)),((74,118,40),(124,150,66))))];x=r.uniform(-4,22,52000);y=r.uniform(-14,20,52000);e=ed[np.clip(((y+16)/146*1799).astype(int),0,1799),np.clip(((x+60)/120*1499).astype(int),0,1499)];ok=(e+r.normal(0,.35,len(x)))>.2;s.scatter(T,np.stack([x,y,G(x,y)],1)[ok],r.uniform(.18,.42,ok.sum()),seed=2);s.cam((0,-13.5,5.0),(0,6,-.6),50);s.RK=dict(mist=(70,420),hazemax=(.4,.3,.22)[i],hz=((150,156,162),(180,194,206),(196,212,226))[i],ex=(.36,.22,.02)[i],sat=(.85,1.,1.12)[i]);return s
def spec(v,**k):
    s=Scene(el=48,az=-140,clouds=.45,sunk=1.8,**k);X,Y=s.grid(-60,60,-16,130,1500,1800);q=(fbm(X*.06,Y*.06,6)-.5)*2;h=q*.4*sm(6,24,Y)+fbm(X*1.2,Y*1.2,5)*.06+rid(X*.017+3,Y*.017,7)*17*sm(74,125,Y);s.land(h,green(X,Y,(78,116,42),(108,136,56)),fine=6,bump=1.);G=lookup(h,s.g);r=np.random.default_rng(3);T=[tuft(f'st{j}',a,11,1.,.022,.5,j) for j,a in enumerate((((88,138,46),(116,152,58)),((76,122,40),(132,152,70))))];x=r.uniform(-16,16,56000);y=r.uniform(-9,30,56000);P0=(-2.35,-.6);ok=~((np.abs(x-P0[0])<.85)&(np.abs(y-P0[1])<.70))&~((np.abs(x-4.6)<.62)&(np.abs(y-.4)<.45));s.scatter(T,np.stack([x,y,G(x,y)],1)[ok],r.uniform(.16,.38,ok.sum()),seed=2);s.forest(h,sm(.40,.5,fbm(X*.05+3,Y*.05,5))*(Y>40)*(Y<110),16000,7.,kinds=(0,1,2,3),seed=5)
    box3(s,P0[0],P0[1],.17,1.5,1.2,.10,(60,64,68));box3(s,P0[0],P0[1],.235,1.36,1.06,.03,(250,250,248),.95);
    c=(.15,.6);z0=1.9
    for a in(.6,2.7,4.8):tube(s,[(c[0],c[1],z0),(c[0]+1.15*math.cos(a),c[1]+1.0*math.sin(a),.02)],.045,.035,(40,42,46),.4)
    cyl(s,c[0],c[1],z0-.15,z0+.75,.05,(196,200,204),.3,.8);cyl(s,c[0],c[1],z0-.12,z0+.12,.12,(30,32,36),.4)
    e=(P0[0],P0[1]) if v<.5 else (2.45,-.7);zt=z0+.68;tube(s,[(c[0]-(e[0]-c[0])*.22,c[1]-(e[1]-c[1])*.22,zt),(c[0],c[1],zt),(e[0],e[1],zt)],.04,.035,(196,200,204),.3);cyl(s,c[0]-(e[0]-c[0])*.22,c[1]-(e[1]-c[1])*.22,zt-.14,zt+.14,.12,(40,44,50),.5);cyl(s,e[0],e[1],zt-.42,zt+.08,.095,(28,30,34),.35);cyl(s,e[0],e[1],zt-.56,zt-.40,.06,(214,120,40),.4)
    box3(s,4.6,.4,.36,1.1,.75,.62,(214,140,38),.5);box3(s,4.6,.4,.40,1.14,.79,.05,(40,40,42),.5);box3(s,4.6,.36,.70,.72,.5,.05,(66,70,76),.3);o=box3(s,4.6,.62,.96,.72,.04,.5,(66,70,76),.3);o.rotation_euler=(-.25,0,0);o=box3(s,4.6,.593,.96,.64,.03,.42,(40,120,170),.2);o.rotation_euler=(-.25,0,0)
    tube(s,[(e[0],e[1],zt+.05),(c[0]+.2,c[1]+.1,z0+.2),(c[0]+.9,c[1]-.1,.6),(3.4,.2,.22),(4.2,.3,.5)],.022,.022,(24,24,26),.5);s.cam((.6,-9.6,4.3),(.6,2.2,-.62),52);s.RK=dict(mist=(40,190),hazemax=.42,ex=.36);return s
def hills(v,**k):
    lit=v<.5;s=Scene(el=36 if lit else 86,az=-72,clouds=0,sunk=2.1 if lit else 1.15,**k)
    if not lit:dims(s,1.25)
    X,Y=s.grid(-72,72,-52,62,1700,1350);q=(fbm(X*.05,Y*.05,6)-.5)*2;wx,wy=X+7*fbm(X*.045+4,Y*.045,3),Y+7*fbm(X*.045,Y*.045+9,3);h=rid(wx*.062+1.3,wy*.062+2,6,.43)*14+q*2;h=erode(h,s.cell,30,.35,1.05);sl,_,_=s.slope(h);md=sm(.545,.57,fbm(X*.07+7,Y*.055+3,5))*(sl<.9);col=bl(green(X,Y,(48,76,34),(62,90,40)),green(X,Y,(150,160,84),(176,176,100)),md);s.land(h,col,fine=4,bump=.8);s.forest(h,(1-md)*.95,260000,1.25,kinds=(0,1,1,0),seed=5);s.cam((0,-46,92),(0,1,6),44);s.RK=dict(mist=(900,1000),hazemax=0,ex=1.1 if lit else .55);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(fn,**getattr(q,'RK',{}));print('ok',a,flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
