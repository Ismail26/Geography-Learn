"""Light and plants: the seven-step landscape, three surfaces, a lake from mirror to rough, a glowing iron ball, a drying maize field with its NDVI, and one leaf. python land14.py W H SPP OUT scene:value ..."""
import sys
A14=sys.argv[1:];sys.argv=['x']
from land13 import *
ARG=A14
def dish(s,x,y,z,R,az,tilt):
    import mathutils
    M=mathutils.Matrix.Translation((x,y,z+R*1.25))@mathutils.Matrix.Rotation(az,4,'Z')@mathutils.Matrix.Rotation(tilt,4,'X');st=[]
    for r in np.linspace(.04,1,14):st.append([tuple(M@mathutils.Vector((r*R*math.cos(a),r*R*math.sin(a),.34*R*r*r))) for a in np.linspace(0,6.283,49)[:-1]])
    n=48;V=[p for q in st for p in q];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(13) for j in range(n)]+[tuple(range(n))];o=pmesh(s,'dish',V,F,(236,238,240),rough=.45);md=o.modifiers.new('t','SOLIDIFY');md.thickness=.05*R
    P=lambda a,b,c:tuple(M@mathutils.Vector((a*R,b*R,c*R)))
    for a in(.5,2.6,4.7):tube(s,[P(.85*math.cos(a),.85*math.sin(a),.25),P(0,0,.86)],.028*R,.028*R,(200,204,208),.4)
    pmesh(s,'feed',[P(.09*math.cos(a),.09*math.sin(a),c) for c in(.76,.94) for a in np.linspace(0,6.283,9)[:-1]],[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]+[tuple(range(8)),tuple(range(8,16))],(70,76,84))
    for a in np.linspace(0,6.283,9)[:-1]:tube(s,[P(.06*math.cos(a),.06*math.sin(a),-.02),P(.92*math.cos(a),.92*math.sin(a),.27)],.03*R,.02*R,(170,176,182),.5)
    cyl(s,x,y,z-.3,z+R*.55,R*.30,(226,228,230),.6);cyl(s,x,y,z+R*.5,z+R*1.2,R*.17,(150,156,162),.5,.4)
def journey(v,**k):
    s=Scene(el=38,az=-62,clouds=.45,sunk=1.8,**k);X,Y=s.grid(-70,70,-30,190,1400,1800);q=(fbm(X*.05,Y*.05,6)-.5)*2;c=np.abs(X+1.5-9*np.sin(Y*.045+.6)-.02*Y);w=4.6+q*1.4;h=mix(-2.2,.9,sm(w-1.5,w+2.6,c))+q*1.*sm(7,20,c)+fbm(X*.8,Y*.8,5)*.12+rid(X*.017+2,Y*.017,7)*21*sm(95,165,Y);pad=sm(7.5,5,np.hypot(X-18,(Y+3)*1.1));h=mix(h,1.1,pad);sl,_,_=s.slope(h);u=(np.floor(X/13)*7+np.floor(Y/11)*3)%5
    F=np.stack([lin(a) for a in((112,146,60),(204,182,104),(92,128,50),(158,132,88),(144,164,82))])[u.astype(int)%5]*(.75+.5*fbm(X*.7,Y*.7,5)[...,None])*(1+.10*np.sin(X*5+u))[...,None];fm=sm(9,11,c+q)*(Y>8)*(Y<78)*(X>-4);col=bl(green(X,Y,(84,114,46),(116,132,62)),F,fm);col=bl(col,rock(X,Y,h),sm(1.,1.6,sl));col=bl(col,lin((192,174,132)),sm(.35,-.1,h));col=bl(col,lin((150,150,148)),pad*.9);s.land(h,col,fine=3,bump=1.);s.water(h,-.05,deep=(12,62,88),shal=(76,140,140),k=.9,wave=.4,ws=1.1);G=lookup(h,s.g)
    s.forest(h,sm(.36,.44,fbm(X*.05+3,Y*.05+2,5))*(h>.45)*(sl<1.2)*np.where(fm>.3,.0,1)*(1-sm(10,8.5,np.hypot(X-18,(Y+3)*1.1)))*(Y>-13+((X>-6)*20)),52000,3.4,kinds=(0,1,2,3),seed=4);dish(s,15.4,-3.4,1.1,3.3,2.2,-.74);box3(s,22.,-1.6,2.3,5.6,3.4,2.4,(232,230,222),rz=.12);box3(s,22.,-1.6,3.6,6.,3.8,.24,(92,98,106),rz=.12)
    for i in range(3):box3(s,20.3+i*1.7,-3.46+i*.2,2.4,1.,.1,.9,(40,58,74),.15,rz=.12)
    r=np.random.default_rng(4);T=[tuft(f'jt{i}',a,9,1.,.03,.45,i) for i,a in enumerate((((104,140,52),(132,156,66)),((92,128,46),(150,154,74))))];x=r.uniform(-26,26,9000);y=r.uniform(-20,14,9000);g=G(x,y);ok=(g>.5)&(np.hypot(x-18,(y+3)*1.1)>7.4);s.scatter(T,np.stack([x,y,g],1)[ok],r.uniform(.2,.5,ok.sum()),seed=2);s.cam((5.5,-37,12.5),(5.5,20,5.0),50);s.RK=dict(mist=(50,230),hazemax=.42,ex=.36);return s
def trio(v,**k):
    s=Scene(el=44,az=-130,clouds=.35,sunk=1.8,**k);X,Y=s.grid(-60,60,-26,150,1500,1900);q=(fbm(X*.08,Y*.08,6)-.5)*2;L=-6.8+q*.8-.06*Y;R=6.8+q*1.6+.06*Y;h=.7+fbm(X*.9,Y*.9,5)*.10+q*.2;so=(X>L)&(X<R);fur=np.sin((X-.0*Y)*7.4);h=h+np.where(so,.10*fur*sm(0,.8,X-L)+.35*(fbm(X*3,Y*3,5)-.5),0);h=mix(h,-2.6,sm(R-.1,R+5.,X));h=h+rid(X*.02+2,Y*.02,7)*15*sm(70,125,Y);col=green(X,Y,(74,112,40),(98,128,52));e=np.where(so[...,None],lin((150,104,68))*(.62+.5*fbm(X*1.6,Y*1.6,6)[...,None]+.10*fur[...,None]),col);e=bl(e,col,sm(56,64,Y+q*4));e=bl(e,lin((128,104,76)),sm(.35,-.1,h)*(X>R-1));s.land(h,e,fine=5,bump=1.7);s.water(h,.0,deep=(6,34,52),shal=(40,96,100),k=1.6,wave=.35,ws=1.3);s.forest(h,(X<L-1.2)*.95*(Y<62)+(Y>66)*(h>.4)*.7,60000,3.,kinds=(0,1,1,0),seed=5);s.cam((0,-31,20.),(0,3,0),50);s.RK=dict(mist=(60,240),hazemax=.40,ex=.36);return s
def mirror(v,**k):
    i=round(v*4);wv=(.006,.05,.16,.42,.95)[i];ro=(.0,.02,.05,.09,.17)[i];s=Scene(el=16,az=9,clouds=.55,sunk=1.5,**k);X,Y=s.grid(-150,150,-32,330,1500,2000);q=(fbm(X*.04,Y*.04,6)-.5)*2;d=np.hypot(X/1.25,np.maximum(Y-22,0)*.92)+q*9;h=mix(-7,1.6,sm(54,74,d))+q*1.6*sm(60,90,d)+fbm(X*.7,Y*.7,5)*.16+(6+rid(X*.012+4.3,Y*.012+1,8)*66)*sm(128,235,Y+np.abs(X)*.25+q*9)+rid(X*.02+1,Y*.02,7)*20*sm(74,120,np.abs(X)+Y*.15);sl,_,_=s.slope(h);col=green(X,Y,(74,102,46),(108,122,60));col=bl(col,rock(X,Y,h),sm(.8,1.4,sl));col=bl(col,np.array([.86,.89,.94]),sm(30,40,h+q*5)*sm(1.9,1.2,sl));col=bl(col,lin((176,160,126)),sm(.7,.1,h));s.land(h,col,fine=2.4,bump=1.2);s.water(h,.0,deep=(5,26,38),shal=(30,72,78),k=1.2,wave=wv,ws=(.7,.7,.8,.75,.6)[i],rough=ro);s.forest(h,(h>.9)*(h<24)*sm(1.5,.9,sl)*sm(.30,.42,fbm(X*.03+3,Y*.03,5)),150000,5.2,kinds=(2,3,2,1),seed=4);A_=[o for o in bpy.data.objects if o.type=='LIGHT'][0];B_=A_.copy();B_.data=A_.data.copy();s.sc.collection.objects.link(B_);A_.visible_glossy=False;B_.visible_diffuse=False;B_.data.energy=A_.data.energy*(.5,.4,.12,.07,.045)[i];s.cam((0,-27,5.6),(0,30,2.9),52);s.RK=dict(mist=(90,420),hazemax=.55,ex=.62);return s
def ball(v,**k):
    """v 0: workshop by window light; v 1: lit only by the ball, in white"""
    s=Scene(el=30,az=-120,clouds=0,sunk=.0001,**k);sc=s.sc;w=bpy.data.worlds.new('d');sc.world=w;t=nt(w);t.nodes['Background'].inputs[0].default_value=(.5,.6,.8,1);t.nodes['Background'].inputs[1].default_value=.05 if v<.5 else 0
    def tm(name,a,b,rough,metal=0,sc_=6,bmp=.25):
        m=bpy.data.materials.new(name);t=nt(m);N,L=t.nodes,t.links;p=N['Principled BSDF'];co=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc_;n.inputs['Detail'].default_value=10;n.inputs['Roughness'].default_value=.66;L.new(co.outputs['Object'],n.inputs[0]);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.34;r.color_ramp.elements[1].position=.68;r.color_ramp.elements[0].color=(*lin(a),1);r.color_ramp.elements[1].color=(*lin(b),1);L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bmp;bu.inputs['Distance'].default_value=.05;L.new(n.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal']);return m,N,L,p,co,r,bu
    def bx(x,y,z,a,b,c,m,bv=.04,ry=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,0,ry));o=bpy.context.object;o.scale=(a,b,c);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);q=o.modifiers.new('b','BEVEL');q.width=bv;q.segments=3;o.data.materials.append(m);return o
    br,N,L,p,co,r,bu=tm('br',(96,52,40),(150,86,64),.9,0,7,.5);bk=N.new('ShaderNodeTexBrick');bk.inputs['Scale'].default_value=1.;bk.inputs['Brick Width'].default_value=1.05;bk.inputs['Row Height'].default_value=.36;bk.inputs['Mortar Size'].default_value=.028;bk.inputs['Mortar'].default_value=(*lin((122,114,104)),1);mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(math.pi/2,0,0);L.new(co.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],bk.inputs['Vector']);L.new(r.outputs[0],bk.inputs['Color1']);h2=N.new('ShaderNodeHueSaturation');h2.inputs['Value'].default_value=.66;L.new(r.outputs[0],h2.inputs['Color']);L.new(h2.outputs[0],bk.inputs['Color2']);L.new(bk.outputs['Color'],p.inputs['Base Color']);b2=N.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.8;b2.inputs['Distance'].default_value=.05;b2.invert=True;L.new(bk.outputs['Fac'],b2.inputs['Height']);L.new(bu.outputs[0],b2.inputs['Normal']);L.new(b2.outputs[0],p.inputs['Normal'])
    bx(0,4.2,3,22,.3,12,br);fl=tm('fl',(70,66,62),(118,112,104),.85,0,3,.4)[0];bx(0,0,-1.9,22,14,.3,fl)
    ir=tm('ir',(54,56,60),(112,114,118),.38,.85,5,.18)[0];wd=tm('wd',(70,46,28),(126,88,54),.8,0,4,.5)[0]
    bpy.ops.mesh.primitive_cylinder_add(radius=1.25,depth=1.5,location=(-1.7,0,-1.0),vertices=48);bpy.context.object.data.materials.append(wd)
    bx(-1.7,0,-.12,2.3,1.35,.30,ir,.08);bx(-1.7,0,.22,1.15,.72,.6,ir,.12);bx(-1.75,0,.76,2.7,.95,.55,ir,.05)
    V=[];n=20
    for i in range(15):
        f=i/14;R=.40*(1-f)**.62+.01
        for j in range(n):a=j/n*6.283;V.append((-.42+f*1.55,math.cos(a)*R,.98-.30*(1-f)-.02+math.sin(a)*R*.78+.10*f))
    o=pmesh(s,'horn',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(14) for j in range(n)],(90,92,96));o.data.materials[0]=ir
    bx(-4.6,2.2,-.9,1.5,1.2,1.9,wd,.03,.2);bx(-4.6,2.0,.32,.36,.34,.7,ir,.05,.2)
    for i,(x,l) in enumerate(((2.2,2.3),(2.75,2.),(3.3,2.5),(3.85,1.8),(4.4,2.2))):
        tube(s,[(x,3.95,3.6),(x,3.95,3.6-l)],.05,.05,(120,84,52));bx(x,3.95,3.6-l,(.5,.3,.62,.24,.42)[i],.2,.26,ir,.04)
    bx(3.3,4.0,3.75,3.2,.1,.14,wd,.02)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.92,location=(-1.75,0,1.93),segments=96,ring_count=64);b=bpy.context.object;bpy.ops.object.shade_smooth();m,N,L,p,co,r,bu=tm('ba',(62,64,68),(128,130,134),.42,.7,5,.15)
    if v>.5:
        lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=1.;mr.inputs[4].default_value=.42;L.new(lw.outputs['Facing'],mr.inputs[0]);n2=N.new('ShaderNodeMapRange');n2.inputs[1].default_value=.3;n2.inputs[2].default_value=.7;n2.inputs[3].default_value=.72;n2.inputs[4].default_value=1.15;L.new(r.inputs[0].links[0].from_socket,n2.inputs[0]);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(mr.outputs[0],mu.inputs[0]);L.new(n2.outputs[0],mu.inputs[1]);m3=N.new('ShaderNodeMath');m3.operation='MULTIPLY';L.new(mu.outputs[0],m3.inputs[0]);lp=N.new('ShaderNodeLightPath');mq=N.new('ShaderNodeMapRange');mq.inputs[3].default_value=26.;mq.inputs[4].default_value=1.7;L.new(lp.outputs['Is Camera Ray'],mq.inputs[0]);L.new(mq.outputs[0],m3.inputs[1]);p.inputs['Emission Color'].default_value=(1,1,1,1);L.new(m3.outputs[0],p.inputs['Emission Strength'])
    b.data.materials.append(m)
    if v<.5:
        import mathutils
        for loc,E,sz,cl_ in(((-7,-5,7),1500,2.5,(.80,.9,1.)),((6,-6,4),420,3,(1,.85,.7))):
            l=bpy.data.lights.new('a','AREA');l.energy=E;l.size=sz;l.color=cl_;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(mathutils.Vector((-1,0,1))-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
    sc.cycles.diffuse_bounces=4;s.cam((-.25,-9.6,2.2),(-.25,0,1.30),45);s.RK=dict(mist=(900,1000),hazemax=0,ex=.3 if v<.5 else .0,sat=1.05);return s
# ---------- maize ----------
def vmat(name,tr=.3):
    m=bpy.data.materials.new(name);t=nt(m);N,L=t.nodes,t.links;b=N['Principled BSDF'];a=N.new('ShaderNodeAttribute');a.attribute_name='col';o=N.new('ShaderNodeObjectInfo');mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=.75;mr.inputs[4].default_value=1.2;L.new(o.outputs['Random'],mr.inputs[0]);sc=N.new('ShaderNodeVectorMath');sc.operation='SCALE';L.new(a.outputs['Color'],sc.inputs[0]);L.new(mr.outputs[0],sc.inputs[3]);L.new(sc.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.5;b.inputs['Specular IOR Level'].default_value=.3;tl=N.new('ShaderNodeBsdfTranslucent');L.new(sc.outputs[0],tl.inputs[0]);mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=tr;L.new(b.outputs[0],mx.inputs[1]);L.new(tl.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0]);return m
def vmesh(name,V,F,C,mat):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,q)) for q in V],[],F);me.shade_smooth();a=me.attributes.new('col','FLOAT_COLOR','POINT');C=np.asarray(C,'f4');a.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1),'f4')],1).ravel());me.materials.append(mat);return me
def maize(name,d,seed,mat):
    """one plant, one unit tall; d 0 fresh to 1 dead; the colour lags behind the damage"""
    d=d**1.6
    r=np.random.default_rng(seed);V=[];F=[];C=[];gr,ye,bn=lin((66,120,34)),lin((178,172,62)),lin((166,128,78))
    def cl_(e):e=np.clip(e,0,1);return gr*(1-min(1,e*2))+ye*min(1,e*2) if e<.5 else ye*(2-2*e)+bn*(2*e-1)
    for i in range(9):
        z=i/8*.9;w=.022*(1-.6*i/8)
        for j in range(6):a=j*math.pi/3;V.append((math.cos(a)*w,math.sin(a)*w,z));C.append(cl_(d*1.05-.1)*.9)
    F+=[(i*6+j,i*6+(j+1)%6,i*6+6+(j+1)%6,i*6+6+j) for i in range(8) for j in range(6)];a0=r.uniform(0,6.28);n=11
    for b in range(n):
        z0=.10+.72*b/n;a=a0+b*math.pi+r.normal(0,.35);l=(.42+.25*math.sin(b/n*3.1))*r.uniform(.85,1.1);dr=.9+1.5*d*r.uniform(.6,1.2)+(1-b/n)*.4;up=1.05-.5*d;i0=len(V);wd=.047*(1-.45*d);px,py=-math.sin(a),math.cos(a);x=y=0;z=z0;an=up;e0=d*1.15+(1-b/n)*.35*d-.05
        for t in range(9):
            f=t/8;w=wd*math.sin(min(1,f*1.6+.35)*math.pi/2)*(1-f**3)+.002;ex=e0+f*f*.45*sm(.05,.4,d);tw=d*r.uniform(-.5,.5)
            for sg,dz in((-1,.012),(0,-.004),(1,.012)):V.append((x+px*w*sg*math.cos(tw),y+py*w*sg*math.cos(tw),z+dz+w*sg*math.sin(tw)));C.append(cl_(ex+abs(sg)*.08*d)*(1.18 if sg==0 else 1))
            x+=math.cos(a)*math.cos(an)*l/8;y+=math.sin(a)*math.cos(an)*l/8;z=max(.01,z+math.sin(an)*l/8);an-=dr*2/8
        F+=[(i0+t*3+j,i0+t*3+j+1,i0+t*3+4+j,i0+t*3+3+j) for t in range(8) for j in(0,1)]
    for q in range(7):
        a=r.uniform(0,6.28);i0=len(V);l=r.uniform(.10,.16)
        for f in(0,.5,1):
            for sg in(-1,1):V.append((math.cos(a)*l*.6*f-math.sin(a)*.007*sg,math.sin(a)*l*.6*f+math.cos(a)*.007*sg,.88+l*f));C.append(lin((206,180,110)))
        F+=[(i0,i0+1,i0+3,i0+2),(i0+2,i0+3,i0+5,i0+4)]
    return vmesh(name,V,F,C,mat)
def ndc(n):
    P=[(0,(150,96,60)),(.2,(214,150,84)),(.4,(246,226,120)),(.6,(128,196,84)),(.82,(16,110,52))];n=np.asarray(n,float);return lin(np.stack([np.interp(n,[p[0] for p in P],[p[1][i] for p in P]) for i in range(3)],-1))
def crop(v,**k):
    s=Scene(el=42,az=-122,clouds=.5,sunk=1.8,**k);X,Y=s.grid(-44,44,-16,130,1300,1700);q=(fbm(X*.06,Y*.06,6)-.5)*2;h=q*.5*sm(4,26,Y)+fbm(X*1.1,Y*1.1,5)*.10+rid(X*.02+2,Y*.02,7)*13*sm(80,125,Y);row=.5+.5*np.cos(X*2*math.pi/1.15);h=h+.07*row*(Y<52);so=lin((126,92,62))*(.62+.62*fbm(X*2,Y*2,6))[...,None]*(1+.16*v);col=np.where((Y<52)[...,None],so,green(X,Y,(96,120,54),(128,136,72)));s.land(h,col,fine=6,bump=1.4);G=lookup(h,s.g);r=np.random.default_rng(3);P=[]
    for i in range(-38,39):
        for y in np.arange(-9,52,.42):P.append((i*1.15+r.normal(0,.04),y+r.normal(0,.06)))
    P=np.array(P);x,y=P.T;st=np.clip(v*1.0+(fbm(x*.13+4,y*.13,4)-.5)*1.1*math.sin(math.pi*min(1,v*1.0))*.62+r.normal(0,.05,len(x)),0,1);n=9;M=vmat('mz');K=[maize(f'mz{i}',i/(n-1),i%3,M) for i in range(n)];s.scatter(K,np.stack([x,y,G(x,y)],1),r.uniform(1.75,2.25,len(x))*(1-.10*st),idx=np.round(st*(n-1)).astype(int),seed=2);s.forest(h,sm(.40,.5,fbm(X*.05+3,Y*.05,5))*(Y>58)*(Y<96),9000,6.5,kinds=(0,1,2,3),seed=5);s.cam((0,-15.5,6.4),(0,8,.6),50);s.RK=dict(mist=(50,200),hazemax=.42,ex=.36);s.v=v;return s
def ndpass(s,fn):
    """the same view painted by NDVI, flat and unlit"""
    sc=s.sc;w=bpy.data.worlds.new('d');sc.world=w;nt(w).nodes['Background'].inputs[1].default_value=0;[setattr(o,'hide_render',True) for o in bpy.data.objects if o.type=='LIGHT'];nd=lambda e:.82-.61*np.clip(e,0,1)
    for me in bpy.data.meshes:
        if me.name[:2]=='mz':
            c=np.empty(len(me.vertices)*4,'f4');a=me.attributes['col'].data;a.foreach_get('color',c);d=int(me.name[2:3])/8;C=ndc(np.full(len(me.vertices),nd(d)));z=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',z);C=C*(.72+.38*np.clip(z[2::3],0,1))[:,None];a.foreach_set('color',np.concatenate([C.astype('f4'),np.ones((len(C),1),'f4')],1).ravel())
        if me.name[:4]=='land':
            y=s.Y.ravel();C=np.where((y<52)[:,None],ndc(.14)*(.9+.2*fbm(s.X*2,s.Y*2,4)).ravel()[:,None],ndc(.55));me.attributes['col'].data.foreach_set('color',np.concatenate([C.astype('f4'),np.ones((len(C),1),'f4')],1).ravel())
    for m in bpy.data.materials:
        if not m.node_tree:continue
        N,L=m.node_tree.nodes,m.node_tree.links;out=[q for q in N if q.type=='OUTPUT_MATERIAL'];im=[q for q in N if q.type=='TEX_IMAGE'];e=N.new('ShaderNodeEmission')
        if not out:continue
        if m.name[:2]=='mz' or m.name[:4]=='land':a=N.new('ShaderNodeAttribute');a.attribute_name='col';L.new(a.outputs['Color'],e.inputs[0])
        else:e.inputs[0].default_value=(*ndc(.78),1)
        if im and out[0].inputs[0].links and out[0].inputs[0].links[0].from_node.type=='MIX_SHADER':L.new(e.outputs[0],out[0].inputs[0].links[0].from_node.inputs[2])
        else:L.new(e.outputs[0],out[0].inputs[0])
    sc.cycles.samples=16;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;im=sc.render.image_settings
    try:im.media_type='IMAGE'
    except Exception:pass
    im.file_format='PNG';im.color_mode='RGB';sc.render.filepath=fn+'_n.png';bpy.ops.render.render(write_still=True)
# ---------- one leaf ----------
def onleaf(s,name,c,d,x,y,z,S,rx,ry,rz,seed=1,nu=420,nw=300):
    """c: chlorophyll 0..1, d: dryness 0..1"""
    import mathutils
    u,w=np.meshgrid(np.linspace(0,1,nu),np.linspace(-1,1,nw),indexing='ij');pr=np.sin(np.pi*np.clip(u,0,1)**.72)**.80*(1-.25*u);edge=1+.02*np.sin(u*150)*(np.abs(w)>.9);W=.40*pr*edge;X=w*W;Y=u*1.32
    # side veins sweep forward from the midrib
    aw=np.abs(w);ph=(u-.20*aw**.9*(1-.3*u))*11.;dv=np.abs((ph%1)-.5);vein=np.exp(-((.5-dv)/.055)**2)*(1-.45*aw)*(u>.03)*(u<.95);mid=np.exp(-(X/(.013*(1.25-u)))**2);fine=np.abs(vn(X*62+seed,Y*62)-.5)*2;fv=np.exp(-(fine/.13)**2);ns=fbm(X*9+seed*3,Y*9,6)
    Z=-.020*mid-.012*vein+.022*np.cos(((ph%1)-.5)*2*np.pi)*(1-aw)*aw*2.4+.10*X**2*3-.16*(Y-.5)**2+.010*(ns-.5)
    cu=d**1.3;Z=Z+cu*(1.55*X**2*(1+.6*np.sin(u*9+seed))+.10*np.sin(u*17+w*3+seed)*aw+.05*(fbm(X*7+4,Y*7,4)-.5)*2);X=X*(1-.36*cu*aw);Y=Y-cu*.10*aw
    dk,mg,yl=lin((30,82,26)),lin((86,138,40)),lin((178,184,46));cc=np.clip(c+(ns-.5)*.30-.10*(1-vein)*(1-c)*0,0,1)[...,None];col=np.where(cc>.5,mg*(2-2*cc)+dk*(2*cc-1),yl*(1-2*cc)+mg*2*cc);col=col*(.84+.32*ns)[...,None];lv=np.where(c>.4,1,0);col=bl(col,lin((168,186,104)) if c>.35 else lin((232,222,140)),np.clip(mid*.85+vein*.42+fv*.10,0,1));b1,b2=lin((150,106,58)),lin((98,64,38));dr=sm(.0,.30,d*1.30-.50+(aw**2*.42+.35*(ns-.5)*2+.18*(u-.4))*(d>.03)-(1-d)*.30);col=bl(col,b1*(1-ns[...,None]*.6)+b2*ns[...,None]*.6+0*col,dr);col=bl(col,lin((178,138,86)),dr*np.clip(mid*.7+vein*.4,0,1))
    M=mathutils.Matrix.Translation((x,y,z))@mathutils.Euler((rx,ry,rz)).to_matrix().to_4x4();P=np.stack([X,Z,Y],-1).reshape(-1,3)*S;R=np.array(M.to_3x3());P=P@R.T+np.array((x,y,z));i=np.arange(nu*nw).reshape(nu,nw);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);m=vmat('lf',.38);me=vmesh(name,P[:1],[],col.reshape(-1,3)[:1],m);bpy.data.meshes.remove(me);me=bpy.data.meshes.new(name);me.from_pydata(P.tolist(),[],q.tolist());me.shade_smooth();a=me.attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([col.reshape(-1,3),np.ones((nu*nw,1))],1).astype('f4').ravel());me.materials.append(m);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.46+.35*d;b.inputs['Specular IOR Level'].default_value=.45*(1-.7*d);o=bpy.data.objects.new(name,me);s.sc.collection.objects.link(o);return lambda p:tuple(R@(np.array(p)*S)+np.array((x,y,z)))
def leafy(c,d,**k):
    s=Scene(el=48,az=-150,clouds=.4,sunk=1.55,**k);X,Y=s.grid(-60,60,3,120,500,600);h=np.full(X.shape,-3.)+rid(X*.03,Y*.03,5)*8*sm(50,100,Y);s.land(h,green(X,Y,(92,124,54),(124,140,70)) if d<.5 else bl(green(X,Y,(92,124,54),(124,140,70)),lin((190,166,106)),np.full(X.shape,.35)),fine=2);s.forest(h,(Y>16)*(Y<60)*.8,1400,6.5,kinds=(0,1),seed=5);sag=.42*d
    f=onleaf(s,'waterleaf',c,d,-1.22,0,-1.08,1.80,-.12-.25*d,.06+sag*.6,0,1);onleaf(s,'leafb',min(1,c*.95+.02),d,-.62,.55,-1.22,1.15,-.25-.3*d,.62+sag,.25,2,220,160);onleaf(s,'leafc',min(1,c*1.05),d,-1.78,.6,-1.28,1.15,-.2-.3*d,-.58-sag,-.25,3,220,160);tube(s,[f((0,0,.03)),(-1.20,.06,-1.22),(-1.14,.2,-1.6),(-1.05,.3,-2.2)],.024,.04,(110,132,62) if d<.6 else (130,100,62));tube(s,[(-.62,.55,-1.22),(-.85,.45,-1.4),(-1.12,.3,-1.7)],.02,.02,(110,132,62));tube(s,[(-1.78,.6,-1.28),(-1.55,.45,-1.45),(-1.13,.3,-1.75)],.02,.02,(110,132,62));s.cam((0,-7.6,.25),(0,0,.12),30);cm=s.sc.camera.data;cm.dof.use_dof=True;cm.dof.focus_distance=7.5;cm.dof.aperture_fstop=.12;cm.lens_unit='FOV';s.RK=dict(mist=(30,160),hazemax=.35,ex=.30);return s
def leafg(v,**k):return leafy(v,0.,**k)
def leafd(v,**k):return leafy(.80-.45*v,v,**k)
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(fn,**getattr(q,'RK',{}))
            if n_=='crop':ndpass(q,fn)
            print('ok',a,flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
