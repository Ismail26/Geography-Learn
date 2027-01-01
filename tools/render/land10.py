"""People: hot city day to night with thermal pass, three city models, central places, farm rings, spreading idea, ocean crossings. python land10.py W H SPP OUT scene:value ..."""
import sys
A10=sys.argv[1:];sys.argv=['x']
from land9 import *
from PIL import Image
ARG=A10
def lookup(h,g):
    x0,x1,y0,y1,nx,ny=g;return lambda a,b:h[np.clip((np.asarray(b)-y0)/(y1-y0)*(ny-1),0,ny-1).astype(int),np.clip((np.asarray(a)-x0)/(x1-x0)*(nx-1),0,nx-1).astype(int)]
def lights(st,p=.6):
    """turn on the windows: each pane decides for itself"""
    for m in bpy.data.materials:
        b=m.node_tree and m.node_tree.nodes.get('Principled BSDF')
        if not b or b.inputs['Roughness'].default_value>.0801 or b.inputs['Roughness'].default_value<.0799:continue
        t=m.node_tree;N=t.nodes;L=t.links;g=N.new('ShaderNodeNewGeometry');o=N.new('ShaderNodeObjectInfo');a=N.new('ShaderNodeMath');a.operation='ADD';L.new(g.outputs['Random Per Island'],a.inputs[0]);L.new(o.outputs['Random'],a.inputs[1]);f=N.new('ShaderNodeMath');f.operation='FRACT';L.new(a.outputs[0],f.inputs[0]);q=N.new('ShaderNodeMath');q.operation='LESS_THAN';q.inputs[1].default_value=p;L.new(f.outputs[0],q.inputs[0]);s=N.new('ShaderNodeMath');s.operation='MULTIPLY';s.inputs[1].default_value=st;L.new(q.outputs[0],s.inputs[0]);b.inputs['Emission Color'].default_value=(1,.62,.26,1);L.new(s.outputs[0],b.inputs['Emission Strength'])
# ---------- heat ----------
CH=((0,-50,25),(0,24,4.5),50)
def hot(v,**k):
    el,sk,cl_,ex=[(46,1.8,.35,.35),(9,1.5,.5,.55),(-2,0,0,1.0),(-6,0,0,2.0),(-7,0,0,2.2)][round(v*4)];s=Scene(el=el,az=-118,clouds=cl_,sunk=max(sk,.0001),**k)
    SC.buildings.LIT[0]=(.0,.0,.62,.42,.20)[round(v*4)]
    if v>.4:
        L_=[o for o in bpy.data.objects if o.type=='LIGHT'][0];L_.data.energy=.55 if v<.6 else .16;L_.data.color=(.55,.7,1.);L_.data.angle=.05;import mathutils;L_.rotation_euler=mathutils.Vector((-.6,-.35,.75)).to_track_quat('Z','Y').to_euler()
    X,Y=s.grid(-110,110,-44,260,1500,1800);n=(fbm(X*.045,Y*.045,6)-.5)*2;h=.6+n*.9*sm(20,36,np.hypot(X-3,Y-26))+fbm(X*.8,Y*.8,4)*.12+rid(X*.014+1,Y*.014,7)*22*sm(150,220,Y);rv=np.abs(Y+17-4*np.sin(X*.05)-.05*X);h=mix(h,-1.6,np.exp(-(rv/4.2)**4));R=np.hypot(X-3,(Y-26)*.9)+n*4;city=(R<27)&(rv>6);park=(np.hypot((X+9)/6.5,(Y-14)/5.5)<1);gx=np.abs(X/5.2%1-.5)*5.2;gy=np.abs(Y/5.2%1-.5)*5.2;road=((gx<.42)|(gy<.42))&city&~park;wood=(X<-27+n*5)|(sm(.56,.6,fbm(X*.03+5,Y*.03,5))*(R>31)>.5);u=(np.floor(X/12+np.floor(Y/9)*.41)*7+np.floor(Y/9)*3)%5
    F=np.stack([lin(c) for c in((116,146,64),(196,176,102),(98,130,56),(150,162,82),(170,146,94))])[u.astype(int)%5]*(.75+.5*fbm(X*.7,Y*.7,5)[...,None])*(1+.08*np.sin(X*4+u))[...,None];col=np.where((city&~park)[...,None],lin((146,142,134))*(.75+.5*fbm(X,Y,4)[...,None]),F);col=np.where((wood|park)[...,None]&~road[...,None],green(X,Y,(70,102,42),(96,122,54)),col);col=np.where(road[...,None],lin((74,74,78)),col);em=None
    if v>.4:lp=road*(np.exp(-(((X/2.6)%1-.5)**2+((Y/2.6)%1-.5)**2)/.03));em=(road*.05+lp*.5)[...,None]*np.array([1.,.55,.2])*(.35 if v<.6 else .16)
    s.land(h,col,emis=em,fine=3,bump=.9);tmp=np.where(road,1.,np.where(park,.30,np.where(city,.88,np.where(wood,.06,.24+.10*(u%3)/2))))*1.+(fbm(X*.6,Y*.6,4)-.5)*.08;s.water(h,-.2,deep=(20,72,92),shal=(84,136,124),k=1.,wave=.25,ws=1.);G=lookup(h,s.g);r=np.random.default_rng(5);A=[];T=[];TH=[]
    for i in range(-7,8):
        for j in range(-3,12):
            for a in(-1.35,1.35):
                for b in(-1.25,1.25):
                    x,y=(i+1)*5.2+a-2.6+2.6,(j+1)*5.2+b;q=lambda m:m[int((y+44)/304*1799),int((x+110)/220*1499)]
                    if q(city) and not q(park) and not q(road):
                        d=math.hypot(x-5,y-26)
                        if d<12 and r.random()<.8:T.append((x,y,float(G(x,y))));TH.append(math.exp(-d/8)*2.3+.45)
                        elif r.random()<.93:A.append((x,y,float(G(x,y))))
    s.scatter(SC.houses(),A,np.full(len(A),1.2),rot=np.where(r.random(len(A))<.5,1.5708,0.),seed=2);T=np.array(T);TH=np.array(TH);c5=np.digitize(TH,(.8,1.3,1.9))
    for q in range(4):
        w=c5==q
        if w.any():H=(2.2,4.2,6.6,9.6)[q];s.scatter([SC.bld(f'ht{q}{z}',1.9-.15*z,1.7,H*(.85+.25*z),((222,216,204),(186,200,210),(196,158,132))[int(q+z*3)%3],fl=.42) for z in(0,1,2,.4,1.4)],T[w],np.ones(w.sum()),rot=r.integers(0,2,w.sum())*3.1416,seed=5+q)
    den=np.where(park,.55,np.where(wood,.9,np.where(city,.012,.02)))*(rv>5.5)*(~road);dd=cKDTree(np.concatenate([T,np.array(A)])[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);s.forest(h,den*(dd>1.4)*(Y<230),110000,2.7,kinds=(0,1,0,2),seed=4)
    if v>.4:lights(1.5 if v<.6 else .75,(.62,.55,.22)[round(v*4)-2])
    s.cam(*CH);s.RK=dict(mist=(70,330),hazemax=(.42,.45,.22,.10,.10)[round(v*4)],ex=ex,hz=((196,212,226),(236,190,150),(96,92,120),(26,34,56),(40,48,72))[round(v*4)]);s.tmp=tmp;return s
def thermal(s,fn):
    """same view, every surface glowing by how strongly it holds heat"""
    def em(m,val,attr=False):
        t=m.node_tree;N=t.nodes;L=t.links;e=N.new('ShaderNodeEmission')
        if attr:a=N.new('ShaderNodeAttribute');a.attribute_name='tmp';L.new(a.outputs['Fac'],e.inputs['Strength']);e.inputs[0].default_value=(1,1,1,1)
        else:e.inputs[0].default_value=(val,val,val,1)
        c=next((l.to_node for l in L if l.from_node.type=='BSDF_TRANSPARENT'),None)
        if c is not None:L.new(e.outputs[0],c.inputs[2])
        else:L.new(e.outputs[0],next(n for n in N if n.type=='OUTPUT_MATERIAL').inputs[0])
    lo=next(o for o in bpy.data.objects if o.name.startswith('land'));a=lo.data.attributes.new('tmp','FLOAT','POINT');a.data.foreach_set('value',s.tmp.astype('f4').ravel())
    for m in bpy.data.materials:
        if not m.node_tree:continue
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None);n=m.name
        if n.startswith('land'):em(m,0,True)
        elif n.startswith('w'):em(m,.14)
        elif n.startswith('B_'):em(m,.62 if '_pane_' in n or '_curtain_' in n else 1. if '_roof_' in n else .84)
        elif n[0]=='h' or n[0]=='t':em(m,.62 if b and b.inputs['Roughness'].default_value<.09 else 1. if b and abs(b.inputs['Roughness'].default_value-.8)>.01 else .82)
        else:em(m,getattr(s,'tree',.05))
    w=s.sc.world.node_tree;[w.nodes.remove(q) for q in list(w.nodes) if q.type!='OUTPUT_WORLD']
    for o in bpy.data.objects:
        if o.type=='LIGHT':o.data.energy=0
    c=s.sc;c.cycles.samples=16;c.cycles.use_denoising=False;c.view_settings.view_transform='Raw';c.view_settings.look='None';c.view_settings.exposure=0;im=c.render.image_settings
    try:im.media_type='IMAGE'
    except Exception:pass
    im.file_format='PNG';im.color_mode='BW';im.color_depth='8';c.render.filepath=fn;bpy.ops.render.render(write_still=True)
# ---------- city models ----------
CM=((9,-84,74),(9,3,0),50);RM=39.
def zone(n,X,Y):
    r=np.hypot(X,Y)*(1+.025*np.sin(np.arctan2(Y,X)*5));a=(np.arctan2(Y,X)+6.283)%6.283
    if n==0:z=np.digitize(r,(.18,.36,.58,.80))
    elif n==1:z=np.where(r<.18,0,np.where(((a>.35)&(a<.85))|((a>3.5)&(a<3.95)),1,np.where(((a>=.85)&(a<1.9))|((a>=2.95)&(a<3.5))|(a<=.35),2,np.where((a>=4.9)&(a<5.6),4,3))))
    else:
        P=[[0,0,0],[.52,-.18,0],[-.45,.42,1],[.30,.55,1],[-.20,.30,2],[.22,.26,2],[-.62,-.05,2],[-.2,-.5,3],[.62,.22,3],[-.66,.55,3],[.3,-.62,4],[.78,-.45,4]];z=np.array([p[2] for p in P])[np.argmin([np.hypot(X-p[0],Y-p[1])+(.10 if p[2]==0 else 0) for p in P],0)]
    return np.where(r<1.02,z,5)
def shed(name,col,roof,ch=False):
    V=[];F=[];M=[]
    def q(a,m):i=len(V);V.extend(a);F.append(tuple(range(i,i+len(a))));M.append(m)
    x,y,h=1.75,1.35,1.0
    for a in([(-x,-y),(x,-y)],[(x,-y),(x,y)],[(x,y),(-x,y)],[(-x,y),(-x,-y)]):q([(*a[0],-1),(*a[1],-1),(*a[1],h),(*a[0],h)],0)
    for i in range(4):
        a=-x+i*x/2;b=a+x/2;q([(a,-y,h),(b,-y,h),(b,y,h),(a,y,h)],1);q([(a,-y,h),(b,-y,h),(a,-y,h+.5)],0);q([(b,y,h),(a,y,h),(a,y,h+.5)],0);q([(a,-y,h+.5),(b,-y,h),(b,y,h),(a,y,h+.5)],1);q([(a,y,h),(a,-y,h),(a,-y,h+.5),(a,y,h+.5)],2)
    if ch:
        for i in range(8):t=i*.785;u=t+.785;q([(1.2+.17*math.cos(t),1.+.17*math.sin(t),0),(1.2+.17*math.cos(u),1.+.17*math.sin(u),0),(1.2+.11*math.cos(u),1.+.11*math.sin(u),4.4),(1.2+.11*math.cos(t),1.+.11*math.sin(t),4.4)],3)
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,p)) for p in V],[],F)
    for c in(col,roof,(60,80,92),(166,96,72)):m=bpy.data.materials.new(name);b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=.7;me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(M,'i4'));me.update();return me
def cityz(v,**k):
    n=round(v*2);s=Scene(el=46,az=-126,clouds=.35,sunk=1.8,**k);X,Y=s.grid(-110,130,-62,260,1800,2200);q=(fbm(X*.045,Y*.045,6)-.5)*2;Z=zone(n,X/RM,-Y/RM);inc=Z<5;h=q*1.4*sm(38,50,np.hypot(X,Y))+fbm(X*.8,Y*.8,4)*.12+rid(X*.012+2,Y*.012,7)*26*sm(130,220,Y);B=4.6;gx=np.abs(X/B%1-.5)*B;gy=np.abs(Y/B%1-.5)*B;ax=((np.abs(X)<.75)|(np.abs(Y)<.75)|((np.abs(X+Y)<1.05)))&(np.hypot(X,Y)<130);road=((gx<.32)|(gy<.32))&inc;gd=np.stack([lin(c) for c in((160,156,150),(138,126,114),(164,150,128),(126,142,84),(96,132,60),(0,0,0))]);u=(np.floor(X/13+np.floor(Y/10)*.41)*7+np.floor(Y/10)*3)%5;F=np.stack([lin(c) for c in((118,146,64),(200,180,104),(98,130,56),(160,134,88),(148,162,84))])[u.astype(int)%5]*(.75+.5*fbm(X*.6,Y*.6,5)[...,None])*(1+.08*np.sin(X*4+u))[...,None];col=np.where(inc[...,None],gd[Z]*(.75+.5*fbm(X,Y,4)[...,None]),F);col=np.where(road[...,None],lin((112,110,108)),col);col=np.where(ax[...,None],lin((200,194,180)),col);s.land(h,col,fine=3,bump=.8);r=np.random.default_rng(3);A={i:[] for i in range(5)};T=[];TH=[];zz=lambda x,y:int(zone(n,np.array([x/RM]),np.array([-y/RM]))[0]);bad=lambda x,y,w:abs(x)<w+.5 or abs(y)<w+.5 or abs(x+y)<1.41*w+.8;G=lookup(h,s.g)
    for i in range(-10,10):
        for j in range(-10,10):
            cx,cy=(i+1)*B,(j+1)*B;z=zz(cx,cy)
            if z==1:
                if zz(cx-1.5,cy)<5 and zz(cx+1.5,cy)<5 and not bad(cx,cy,1.6):A[1].append((cx,cy,0))
                continue
            st={0:1.55,2:1.3,3:1.9,4:2.9}.get(z)
            if not st:continue
            for a in np.arange(-B/2+.32+st/2,B/2-.2,st):
                for b in np.arange(-B/2+.32+st/2,B/2-.2,st):
                    x,y=cx+a,cy+b
                    if zz(x,y)!=z or bad(x,y,.25 if z==0 else .8):continue
                    if z==0:d=min(math.hypot(x,y),math.hypot(x-.52*RM,y-.18*RM)*1.5+3 if n==2 else 99);T.append((x,y,0));TH.append(r.uniform(.5,1.)*(2.6+6.2*math.exp(-d/5)))
                    elif r.random()<(0,0,.97,.92,.9)[z]:A[z].append((x,y,0))
    T=np.array(T);TH=np.array(TH);cl_=np.digitize(TH,(2.4,3.8,5.4))
    for c in range(4):
        w=cl_==c
        if w.any():s.scatter([SC.bld(f'm{c}{z}',1.45,1.3,(1.9,3.1,4.6,6.4)[c]*(.9+.15*z),((224,218,206),(186,200,210),(200,164,138))[int(c+z*3)%3],fl=.4) for z in(0,1,2,.4,1.4)],T[w],np.ones(w.sum()),rot=np.zeros(w.sum()),seed=c+2)
    if A[1]:s.scatter([shed('s1',(150,132,120),(128,126,126)),shed('s2',(172,112,86),(112,108,108),True),shed('s3',(176,176,172),(146,152,156))],A[1],np.full(len(A[1]),1.),rot=np.zeros(len(A[1])),seed=7)
    s.scatter([SC.bld('r1',1.12,.95,1.05,(188,120,92),(98,82,76)),SC.bld('r2',1.12,.95,1.2,(206,170,132),(118,70,54)),SC.bld('r3',1.12,.95,.95,(176,104,82),(92,88,90))],A[2],np.ones(len(A[2])),rot=np.zeros(len(A[2])),seed=8);s.scatter(SC.houses(),A[3],np.full(len(A[3]),.80),rot=np.where(r.random(len(A[3]))<.5,1.5708,0.),seed=9);s.scatter([SC.bld('v1',1.7,1.2,.85,(244,240,230),(120,72,56)),SC.bld('v2',1.8,1.3,.8,(236,226,204),(92,92,98))],A[4],np.ones(len(A[4])),rot=np.where(r.random(len(A[4]))<.5,1.5708,0.),seed=10);P=np.concatenate([np.array(q) for q in A.values() if q]+[T]);dd=cKDTree(P[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);wd=sm(.55,.6,fbm(X*.03+5,Y*.03,5));den=np.array([.02,.01,.04,.30,.85,0])[Z]*(dd>.95)*(~road)*(~ax)+(~inc)*(wd*.85+.02)*(~ax);s.forest(h,den*(np.where(Z==1,dd>2.2,1)),190000,1.75,kinds=(0,1,0,2),seed=4);s.cam(*CM);s.RK=dict(mist=(100,420),hazemax=.42,ex=.36)
    # picture of the zones, seen from the same camera
    W,H=1280,800;C,K,FV=[np.array(q,float) for q in CM[:2]]+[CM[2]];f=K-C;f/=np.linalg.norm(f);rt=np.array([f[1],-f[0],0]);rt/=np.linalg.norm(rt);up=np.cross(rt,f);t=math.tan(math.radians(FV/2));px,py=np.meshgrid((np.arange(W)+.5)/W*2-1,(1-(np.arange(H)+.5)/H*2)*H/W);d=f+px[...,None]*t*rt+py[...,None]*t*up;q_=-C[2]/np.minimum(d[...,2],-1e-3);gx_=C[0]+d[...,0]*q_;gy_=C[1]+d[...,1]*q_;z=zone(n,gx_/RM,-gy_/RM);z=np.where(d[...,2]<-.01,z,5);pal=np.array([(214,20,52,255),(96,84,84,255),(240,132,40,255),(255,214,90,255),(120,206,96,255),(0,0,0,0)],'u1');Image.fromarray(pal[z]).resize((640,400),Image.BOX).save(f'fin/zone_{n}.png');return s
# ---------- central places: 6 px per unit, seen straight down ----------
def places():
    R=56/6;S_=R*math.sqrt(3);return [(S_*(q+r/2),-1.5*R*r,2 if q%3==0 and r%3==0 else 1 if (q-r)%3==0 else 0) for r in range(-4,5) for q in range(-7,8)]
def central(v,**k):
    s=Scene(el=44,az=-130,clouds=0,sunk=1.8,**k);X,Y=s.grid(-62,62,-42,42,2200,1500);q=(fbm(X*.06,Y*.06,6)-.5)*2;h=q*.8+fbm(X*.8,Y*.8,4)*.08;P=[p for p in places() if abs(p[0])<66 and abs(p[1])<46];C=np.array(P);d,ix=cKDTree(C[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1));d=d.reshape(X.shape);K=C[ix.reshape(X.shape),2].astype(int);rad=np.array([1.7,3.5,6.4])[K]*(1+.18*q);built=d<rad;u=(np.floor(X/5.2+np.floor(Y/4)*.41)*7+np.floor(Y/4)*3)%6;F=np.stack([lin(c) for c in((120,148,66),(206,186,108),(98,130,56),(164,138,92),(150,164,86),(188,174,104))])[u.astype(int)%6]*(.75+.5*fbm(X*.7,Y*.7,5)[...,None])*(1+.08*np.sin(np.where(u%2<1,X,Y)*5+u))[...,None];rd=np.full(X.shape,9.)
    for a in P:
        for b in P:
            L=math.hypot(a[0]-b[0],a[1]-b[1])
            if a<b and L<17:
                w=.16 if min(a[2],b[2])==0 else .24;ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;t=np.clip((X-a[0])*ux+(Y-a[1])*uy,0,L);wv=.18*np.sin(t/L*math.pi*2+a[0]);rd=np.minimum(rd,np.abs((X-a[0])*uy-(Y-a[1])*ux+wv)+9*((t<=0)|(t>=L)))
    road=rd<.2;g=((np.abs(X/1.9%1-.5)*1.9<.16)|(np.abs(Y/1.9%1-.5)*1.9<.16))&built;wood=sm(.57,.61,fbm(X*.07+5,Y*.07,5))*(d>rad+1.2);col=bl(F,green(X,Y,(70,100,42),(94,120,52)),wood);col=np.where(built[...,None],lin((156,148,130))*(.8+.4*fbm(X,Y,4)[...,None]),col);col=np.where((road|g)[...,None],lin((214,206,190)),col);s.land(h,col,fine=4,bump=.7);r=np.random.default_rng(3);A=[];T=[];G=lookup(h,s.g);bi=lookup(built,s.g);rr=lookup(road,s.g)
    for x in np.arange(-61,61,.95):
        for y in np.arange(-41,41,.95):
            if bi(x,y) and not rr(x,y):
                j=np.argmin(np.hypot(C[:,0]-x,C[:,1]-y));e=math.hypot(C[j,0]-x,C[j,1]-y)
                if abs(x/1.9%1-.5)*1.9<.3 or abs(y/1.9%1-.5)*1.9<.3:continue
                if (C[j,2]==2 and e<3) or (C[j,2]==1 and e<1.1):T.append((x,y,float(G(x,y))))
                elif r.random()<.95:A.append((x,y,float(G(x,y))))
    s.scatter(SC.houses(),A,np.full(len(A),.56),rot=np.where(r.random(len(A))<.5,1.5708,0.),seed=2);s.scatter(SC.towers(),T,np.full(len(T),.70),rot=np.zeros(len(T)),seed=3);edge=(np.minimum(np.abs((X/5.2+np.floor(Y/4)*.41)%1-.5),.5)>.47)|(np.abs((Y/4)%1-.5)>.47);s.forest(h,(wood*.9+edge*.4*(d>rad+.4))*(rd>.6),90000,1.15,kinds=(0,1,0,2),seed=4);s.cam((0,0,200),(0,.01,0),40);c=s.sc.camera.data;c.type='ORTHO';c.ortho_scale=640/6;s.sc.camera.rotation_euler=(0,0,0);s.RK=dict(mist=(900,1000),hazemax=0,ex=.42);return s
# ---------- farm rings ----------
CV_=((8,-66,48),(8,3,0),50);RV=(9.2,17.2,31.2,47.2)
def cow(name,c1,c2):
    P=legs(.42,-.46,.14,.62,.085,.045,.05)+[((-.46,0,.92),(.42,0,.90),.27,.27),((.5,0,1.0),(.78,0,1.05),.17,.13),((.80,0,1.05),(1.02,0,.90),.12,.08)]
    return beast(name,P,lambda x,y,z:lay(np.broadcast_to(lin(c1),(len(x),3)).copy(),c2,sm(.52,.56,fbm(x*3+5,z*3+y*2,3)))*fur(x,y,z),.04,18.)
def sheep(name):
    P=legs(.25,-.28,.10,.35,.045,.03,.03)+[((-.28,0,.58),(.24,0,.58),.24,.24),((.36,0,.66),(.52,0,.62),.10,.07)]
    return beast(name,P,lambda x,y,z:np.where(((z<.32)|(x>.42))[:,None],lin((60,54,50)),lin((226,220,204)))*fur(x,y,z,.5),.035,18.)
def rings(v,**k):
    S_=mix(.62,1.7,v);b=[q*S_ for q in RV];s=Scene(el=42,az=-126,clouds=.35,sunk=1.8,**k);X,Y=s.grid(-120,130,-58,330,1900,2300);q=(fbm(X*.045,Y*.045,6)-.5)*2;D=np.hypot(X,Y)*(1+.02*q);h=.2+q*.5*sm(6,14,D)+fbm(X*.8,Y*.8,4)*.10+rid(X*.012+2,Y*.012,7)*24*sm(190,280,Y);u=(np.floor(X/9+np.floor(Y/7)*.41)*7+np.floor(Y/7)*3)%5;f1=fbm(X*.7,Y*.7,5)[...,None]
    veg=np.stack([lin(c) for c in((104,152,58),(82,132,48),(132,164,72),(104,148,60),(150,130,86))])[((np.floor(X/3.6+np.floor(Y/2.8)*.41)*7+np.floor(Y/2.8)*3)%5).astype(int)]*(.8+.4*f1)*(1+.28*np.sin(Y*7))[...,None];grain=np.stack([lin(c) for c in((222,188,96),(206,170,84),(232,204,122),(190,158,88),(214,184,104))])[u.astype(int)%5]*(.8+.4*f1)*(1+.10*np.sin(np.where(u%2<1,X,Y)*4+u))[...,None];graz=green(X,Y,(118,142,64),(146,154,80));wild=green(X,Y,(162,148,98),(134,136,84));fl=green(X,Y,(64,88,38),(78,98,46));C0=lin((150,140,122))*(.8+.4*f1);R0=4.0;col=np.where((D<R0)[...,None],C0,np.where((D<b[0])[...,None],veg,np.where((D<b[1])[...,None],fl,np.where((D<b[2])[...,None],grain,np.where((D<b[3])[...,None],graz,wild)))));AN=(.25,1.35,2.55,3.8,5.1);rd=np.min([np.where(X*math.cos(a)+Y*math.sin(a)>0,np.abs(X*math.sin(a)-Y*math.cos(a)),99) for a in AN],0);road=rd<.42;g=((np.abs(X/2%1-.5)*2<.16)|(np.abs(Y/2%1-.5)*2<.16))&(D<R0);col=np.where((road|g)[...,None],lin((206,192,160)),col);s.land(h,col,fine=3,bump=.9);G=lookup(h,s.g);r=np.random.default_rng(4);A=[];T=[]
    for x in np.arange(-5,5.1,1.):
        for y in np.arange(-5,5.1,1.):
            e=math.hypot(x,y)
            if e<R0+.2 and min(abs(x*math.sin(a)-y*math.cos(a)) if x*math.cos(a)+y*math.sin(a)>0 else 9 for a in AN)>.65:(T if e<1.6 else A).append((x,y,float(G(x,y))))
    s.scatter(SC.houses(),A,np.full(len(A),.62),rot=np.where(r.random(len(A))<.5,1.5708,0.),seed=2);s.scatter([SC.bld('k1',1.1,1.1,1.7,(214,196,166),(130,74,56)),SC.bld('k2',1.,1.,2.5,(206,190,164),(92,92,98),rh=1.2)],T,np.full(len(T),.8),rot=np.zeros(len(T)),seed=3);barn=[SC.bld('bn',1.9,1.3,.9,(158,52,42),(108,104,102)),SC.houses()[0]];bp=[]
    for _ in range(900):
        x,y=r.uniform(-80,90),r.uniform(-45,90);e=math.hypot(x,y)
        if (R0+1<e<b[0]-1 or b[1]+2<e<b[3]) and all(math.hypot(x-p[0],y-p[1])>(4. if e<b[0] else 9) for p in bp) and min(abs(x*math.sin(a)-y*math.cos(a)) if x*math.cos(a)+y*math.sin(a)>0 else 9 for a in AN)>1.3:bp.append((x,y,float(G(x,y))))
    s.scatter(barn,bp,np.full(len(bp),1.),seed=6);dd=cKDTree(np.array(bp+A)[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);edge=(np.minimum(np.abs((X/9+np.floor(Y/7)*.41)%1-.5),.5)>.485)|(np.abs((Y/7)%1-.5)>.48);den=(((D>b[0]+.3)&(D<b[1]-.3))*.95+((D>b[1])&(D<b[2]))*edge*.12+((D>b[2])&(D<b[3]))*.010+(D>b[3])*(sm(.52,.6,fbm(X*.05+3,Y*.05,5))*.55+.03))*(rd>1.1)*(dd>1.6);s.forest(h,den,170000,2.2,kinds=(0,1,0,2),seed=5);N=9000;x=r.uniform(-80,95,N);y=r.uniform(-50,90,N);e=np.hypot(x,y);w=(e>b[2]+1)&(e<b[3]-1)&(r.random(N)<.16*sm(.45,.6,fbm(x*.12,y*.12,4))*2);s.scatter([sheep('sh'),cow('cw',(120,74,48),(236,230,220))],np.stack([x,y,G(x,y)],1)[w],np.full(w.sum(),1.15),idx=(r.random(w.sum())<.25).astype(int),seed=8);w=(e>R0+1.2)&(e<b[0]-.6)&(r.random(N)<.5);s.scatter([cow('cx',(238,234,226),(40,36,34))],np.stack([x,y,G(x,y)],1)[w][:26],np.full(min(26,w.sum()),.7),seed=9)
    w=(e>b[1]+1)&(e<b[2]-1)&(r.random(N)<.05);P=np.stack([x,y,G(x,y)],1)[w];me=bpy.data.meshes.new('bale');V=[(c*.45,.5*math.cos(t),.45+.45*math.sin(t)) for c in(-1,1) for t in np.linspace(0,6.283,13)[:-1]];me.from_pydata(V,[],[tuple(range(12)),tuple(range(12,24))]+[(i,(i+1)%12,12+(i+1)%12,12+i) for i in range(12)]);m=bpy.data.materials.new('bale');bb=nt(m).nodes['Principled BSDF'];bb.inputs['Base Color'].default_value=(*lin((206,168,92)),1);me.materials.append(m);s.scatter([me],P,np.full(len(P),1.),seed=11);s.cam(*CV_);s.RK=dict(mist=(90,400),hazemax=.42,ex=.36);return s
# ---------- spread: 6.4 px per unit, straight down ----------
def spread(v,**k):
    s=Scene(el=36,az=-132,clouds=0,sunk=1.8,**k);X,Y=s.grid(-56,56,-38,38,2100,1450);q=(fbm(X*.05,Y*.05,6)-.5)*2;px=X*6.4+320;py=200-Y*6.4;cy=np.clip(py,52,196);dm=np.hypot(px-335,(py-cy)*1.1)/52+q*.22;ps=sm(20,5,np.abs(py-116));m=sm(1.,.1,dm)*(1-.80*ps);h=q*1.+fbm(X*.8,Y*.8,4)*.08+m*(1.5+rid(X*.14,Y*.14,8)*7.5);sl,_,_=s.slope(h);u=(np.floor(X/4.2+np.floor(Y/3.2)*.41)*7+np.floor(Y/3.2)*3)%6;F=np.stack([lin(c) for c in((112,140,62),(178,166,98),(94,124,54),(146,130,86),(136,152,78),(120,144,68))])[u.astype(int)%6]*(.75+.5*fbm(X*.7,Y*.7,5)[...,None]);C=[(14,20),(44,10),(50,30),(30,33),(58,18)];P=[(((a+.5)*10-320)/6.4,(200-(b+.5)*7.5)/6.4) for a,b in C];d=np.min([np.hypot(X-a,Y-b)*(1 if i else .8) for i,(a,b) in enumerate(P)],0)*(1+.2*q);built=d<3.;wood=np.maximum(sm(.55,.6,fbm(X*.06+5,Y*.06,5)),sm(.12,.3,m)*sm(3.6,2.8,h))*(d>4);col=bl(F,green(X,Y,(64,94,40),(88,114,50)),np.maximum(wood,sm(.05,.2,m)));col=bl(col,rock(X,Y,h,0,(150,138,122),(100,92,84)),np.maximum(sm(.9,1.5,sl)*sm(.2,.4,m),sm(3.6,4.4,h)));col=bl(col,np.array([.86,.89,.93]),sm(5.0,5.9,h)*sm(3.,1.6,sl));g=((np.abs(X/1.5%1-.5)*1.5<.14)|(np.abs(Y/1.5%1-.5)*1.5<.14))&built;rd=np.full(X.shape,9.)
    for i,j in((0,3),(3,2),(2,4),(1,4),(1,2)):
        a,b=P[i],P[j];L=math.hypot(b[0]-a[0],b[1]-a[1]);ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;t=np.clip((X-a[0])*ux+(Y-a[1])*uy,0,L);rd=np.minimum(rd,np.abs((X-a[0])*uy-(Y-a[1])*ux+1.4*np.sin(t/L*6.28))+9*((t<=0)|(t>=L)))
    col=np.where(built[...,None],lin((156,148,132)),col);col=np.where((g|(rd<.2))[...,None],lin((214,206,190)),col);s.land(h,col,fine=4,bump=.8);G=lookup(h,s.g);bi=lookup(built,s.g);r=np.random.default_rng(3);A=[];T=[]
    for x in np.arange(-55,55,.75):
        for y in np.arange(-37,37,.75):
            if bi(x,y) and abs(x/1.5%1-.5)*1.5>.26 and abs(y/1.5%1-.5)*1.5>.26:(T if min(math.hypot(x-a,y-b) for a,b in P)<1.4 else A).append((x,y,float(G(x,y))))
    for _ in range(420):
        x,y=r.uniform(-54,54),r.uniform(-36,36)
        if float(G(x,y))<1.6:A.append((x,y,float(G(x,y))))
    s.scatter(SC.houses(),A,np.full(len(A),.46),rot=np.where(r.random(len(A))<.5,1.5708,0.),seed=2);s.scatter(SC.towers(),T,np.full(len(T),.62),rot=np.zeros(len(T)),seed=3);s.forest(h,wood*.85*(rd>.6)*(sl<1.6)*sm(4.2,3.6,h),90000,1.,kinds=(0,2,1,3),seed=4);s.cam((0,0,200),(0,.01,0),40);c=s.sc.camera.data;c.type='ORTHO';c.ortho_scale=100;s.sc.camera.rotation_euler=(0,0,0);s.RK=dict(mist=(900,1000),hazemax=0,ex=.38);return s
# ---------- ocean crossings ----------
def pmesh(s,name,V,F,col,rough=.5,metal=0,smooth=True,alpha=None,rz=0,loc=(0,0,0)):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,q)) for q in V],[],F)
    if smooth:me.shade_smooth()
    m=bpy.data.materials.new(name);b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(col),1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if alpha:b.inputs['Alpha'].default_value=alpha
    me.materials.append(m);o=bpy.data.objects.new(name,me);s.sc.collection.objects.link(o);return o
def loft(s,name,st,col,**k):
    """st: rows of equal-length point loops"""
    n=len(st[0]);V=[p for r in st for p in r];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(st)-1) for j in range(n)];F+=[tuple(range(n))[::-1],tuple(range((len(st)-1)*n,len(st)*n))];return pmesh(s,name,V,F,col,**k)
def hull(s,L,B,D,col,sheer=.8,z0=-.7,rough=.45,stern=.7,name='hu',top=0):
    st=[]
    for i in range(33):
        t=i/32;w=B/2*min(1,(1-t)*2.6)**.62*(stern+(1-stern)*min(1,t*3.2));z=D+sheer*(2*t-.9)**2+top;x=(t-.5)*L+(.06*L*t**6);k=max(0,(t-.86)/.14);st.append([(x,-w,z),(x-.02*L*k,-w*.93,z*.5),(x-.05*L*k,-w*.72,z0*.4),(x-.07*L*k,-w*.18,z0),(x-.07*L*k,w*.18,z0),(x-.05*L*k,w*.72,z0*.4),(x-.02*L*k,w*.93,z*.5),(x,w,z)])
    return loft(s,name,st,col,rough=rough)
def lathe(s,name,P,col,n=28,c=(0,0,0),**k):return loft(s,name,[[(x+c[0],r*math.cos(a)+c[1],r*math.sin(a)+c[2]+dz) for a in np.linspace(0,6.283,n+1)[:-1]] for x,r,dz in P],col,**k)
def wing(s,name,r0,r1,col,th=.12,**k):
    """root and tip: (lead x, trail x, y, z)"""
    st=[]
    for f in np.linspace(0,1,10):
        a,b,y,z=[mix(p,q,f) for p,q in zip(r0,r1)];c=a-b;tk=th*c;q=[];pr=[(0,0),(.08,.55),(.3,.9),(.6,.65),(1,0),(.6,-.3),(.3,-.42),(.08,-.32)];st.append([(a-u*c,y,z+w*tk*.6) for u,w in pr])
    return loft(s,name,st,col,**k)
def cross(v,**k):
    n=round(v*3);s=Scene(el=(24,34,38,46)[n],az=(-120,-130,-125,-135)[n],clouds=(.6,.7,.55,.35)[n],sunk=1.8,**k)
    if n<2:
        X,Y=s.grid(-230,230,-36,520,2000,1600);sw=(fbm(X*.10,Y*.06,5)-.5)*1.9+(fbm(X*.4,Y*.28,4)-.5)*.5;d=np.abs(Y*1.);wk=np.exp(-((np.abs(Y)-1.9-.10*np.clip(8-X,0,99))/(.35+.03*np.clip(8-X,0,99)))**2)*(X<9.5)*(X>-60)*.55*sm(.35,.6,fbm(X*1.2,Y*1.2,5));cap=sm(.62,.70,fbm(X*.35,Y*.22,6))*sm(.3,.7,sw)*.7;s.water(np.full(X.shape,-9.),sw*.55,deep=(8,52,78),shal=(30,104,124),k=.5,wave=.55,ws=.8,rough=.07,foam=np.clip(wk+cap,0,1))
    else:
        X,Y=s.grid(-7000,3500,-400,8000,900,800);s.water(np.full(X.shape,-300.),-240.+0*X,deep=(14,62,104),shal=(24,86,120),k=.5,wave=.5,ws=.05,rough=.18,foam=sm(.56,.72,fbm(X*.012,Y*.006,7))*.85)
    if n==0:
        hull(s,17,3.7,1.5,(74,46,30),1.3);hull(s,17.1,3.76,1.05,(206,176,110),1.3,z0=.86,name='hs');lam=lambda t:(t-.5)*17
        for x,H,w in((4.2,11.,5.6),(-.6,12.4,6.4),(-5.2,9.8,4.8)):
            cyl(s,x,0,.5,H+1.4,.12,(120,84,54))
            for i,(z0,z1) in enumerate(((2.6,5.6),(5.9,8.4),(8.7,10.6))):
                z0*=H/11;z1*=H/11;a,b=w*(1-.20*i),w*(1-.20*(i+1));V=[];F=[]
                for p in range(9):
                    for q_ in range(9):f,g=p/8,q_/8;yy=(g-.5)*mix(a,b,f);V.append((x+.2+1.0*math.sin(math.pi*min(1,.12+f*.8))*math.sin(math.pi*(g*.8+.1)),yy,mix(z0,z1,f)))
                for p in range(8):
                    for q_ in range(8):o=p*9+q_;F.append((o,o+1,o+10,o+9))
                o=pmesh(s,'sail',V,F,(238,228,204),.85);o.rotation_euler=(0,0,-.62);o.location=(x-x*math.cos(.62),x*math.sin(.62),0)
                bpy.ops.mesh.primitive_cylinder_add(radius=.06,depth=b*1.05,location=(x+.12,0,z1),rotation=(1.5708,0,-.62),vertices=10);y_=bpy.context.object;m=bpy.data.materials.new('yd');nt(m).nodes['Principled BSDF'].inputs['Base Color'].default_value=(*lin((96,66,44)),1);y_.data.materials.append(m)
        for z,x1 in((8.6,8.6),(6.6,7.6)):pmesh(s,'jib',[(4.8,0,z),(x1+1.6,0,2.6),(5.4,-.7,3.0)],[(0,1,2)],(236,226,202),.85)
        tube(s,[(7.6,0,2.1),(9.4,0,2.7),(11.2,0,3.3)],.12,.06,(120,84,54));[tube(s,[(x,sg*1.5,1.9),(x*.98,0,H)],.025,.02,(50,40,34)) for x,H in((3.4,10),(-1.4,11.5),(-6,9)) for sg in(-1,1)];tube(s,[(11.2,0,3.3),(4.2,0,11.8)],.025,.02,(50,40,34));s.cam((5.,-33.,5.4),(1.4,0,5.9),42)
    if n==1:
        hull(s,24,3.3,2.2,(28,30,34),.55,stern=.6);hull(s,24.05,3.34,.28,(190,60,46),0,z0=-.7,name='hr',stern=.6);box3(s,-1,0,2.55,15.5,2.5,.9,(240,236,226));box3(s,-1,0,3.35,13.5,2.2,.8,(244,240,232));box3(s,4.6,0,4.1,2.2,2.6,.8,(236,230,216));[cyl(s,x,sg*1.27,2.6,2.602,.01,(0,0,0)) for x in() for sg in()]
        for z,w,L in((2.62,1.262,15),(3.4,1.112,13)):[box3(s,-1-L/2+.35+i*.5,-w,z,.24,.03,.30,(26,40,52),.1) for i in range(int(L/.5))]
        for x in(2.4,-1.2,-4.8):cyl(s,x,0,3.6,7.2,.62,(168,66,38));cyl(s,x,0,6.5,7.3,.635,(26,26,28))
        for x in(8.2,-9.2):cyl(s,x,0,2.,9.4,.10,(120,90,60))
        for i in range(6):[box3(s,-6+i*2,sg*1.25,4.05,1.1,.36,.3,(238,234,226)) for sg in(-1,)]
        s.cam((8.,-32.,7.),(.6,0,3.9),44)
    if n==2:
        S=(204,210,216);kw=dict(rough=.22,metal=.75);lathe(s,'fu',[(8.2,.05,-.12),(8.0,.38,-.10),(7.4,.72,-.03),(6.4,.96,0),(4.5,1.05,0),(-1.5,1.05,0),(-4.5,.86,.16),(-7.2,.42,.42),(-8.6,.06,.58)],S,**kw)
        for g in(-1,1):
            wing(s,'wi',(2.3,-1.1,0,-.45),(1.1,-.3,g*12.6,.45),S,.14,**kw);wing(s,'ta',(-6.3,-8.2,0,.55),(-6.9,-8.0,g*4.2,.75),S,.10,**kw)
            for y in(3.5,7.):
                x=2.0-.08*y;z=-.45+.07*y;lathe(s,'en',[(x+1.5,.10,0),(x+1.35,.42,0),(x+.6,.50,0),(x-1.2,.34,0),(x-2.2,.05,.05)],S,c=(0,g*y,z),**kw)
                a=np.linspace(0,6.283,33)[:-1];pmesh(s,'pr',[(x+1.62,g*y+1.45*math.cos(t),z+1.45*math.sin(t)) for t in a],[tuple(range(32))],(120,124,130),.4,alpha=.20)
        pmesh(s,'fin',[(-5.6,.07,.6),(-7.2,.07,3.4),(-8.5,.07,3.4),(-8.6,.07,.5),(-5.6,-.07,.6),(-7.2,-.07,3.4),(-8.5,-.07,3.4),(-8.6,-.07,.5)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3)],(186,60,48),.35,smooth=False);[box3(s,5.4-i*.8,-1.02,.32,.34,.12,.34,(24,38,52),.08) for i in range(13)];pmesh(s,'ck',[(7.55,-.45,.50),(7.55,.45,.50),(6.7,.55,.93),(6.7,-.55,.93)],[(0,1,2,3)],(20,32,44),.08);s.cam((17.,-26.,3.2),(-.3,0,.9),46)
    if n==3:
        W_c=(244,246,248);kw=dict(rough=.22);lathe(s,'fu',[(11.2,.05,-.28),(10.9,.42,-.25),(10.2,.80,-.14),(9.,1.08,-.02),(7.5,1.15,0),(-5,1.15,0),(-8.2,.80,.28),(-10.6,.32,.62),(-11.4,.06,.72)],W_c,**kw)
        for g in(-1,1):
            wing(s,'wi',(3.6,-2.2,0,-.60),(-3.6,-5.0,g*11.4,.55),(214,220,226),.11,rough=.3,metal=.2);pmesh(s,'wl',[(-3.7,g*11.35,.5),(-5.,g*11.35,.5),(-5.4,g*11.7,1.9),(-4.9,g*11.7,1.9)],[(0,1,2,3)],(38,96,160),.3);wing(s,'ta',(-8.6,-10.6,0,.6),(-10.5,-11.4,g*4.2,.95),(214,220,226),.09,rough=.3);x=2.6;lathe(s,'en',[(x+1.55,.50,0),(x+1.3,.68,0),(x+.3,.70,0),(x-1.,.52,0),(x-1.7,.24,0)],(38,96,160),c=(0,g*3.9,-1.02),**kw);lathe(s,'ei',[(x+1.56,.47,0),(x+1.2,.05,0)],(30,32,36),c=(0,g*3.9,-1.02),rough=.4)
        pmesh(s,'fin',[(-7.4,.09,.85),(-10.4,.07,4.4),(-11.7,.07,4.4),(-11.0,.09,.8),(-7.4,-.09,.85),(-10.4,-.07,4.4),(-11.7,-.07,4.4),(-11.0,-.09,.8)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3)],(38,96,160),.3,smooth=False);[box3(s,8.2-i*.42,-1.10,.30,.17,.12,.26,(24,38,52),.08) for i in range(34)];pmesh(s,'ck',[(10.55,-.42,.30),(10.55,.42,.30),(9.75,.62,.78),(9.75,-.62,.78)],[(0,1,2,3)],(20,32,44),.08);s.cam((22.,-29.,3.6),(-.8,0,1.1),44)
    s.RK=dict(mist=(60,900) if n<2 else (400,5000),hazemax=.45,ex=.35);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(fn,**getattr(q,'RK',{}))
            if n_=='hot' and float(v_)==0:thermal(q,f'{OUT}/hot_t.png')
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
