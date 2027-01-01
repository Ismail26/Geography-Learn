"""A real-looking concrete dam: blocks with joints, spillway gates and piers, chute with white water, road, lamps, penstocks, powerhouse, pylons."""
from scenes import *
import scenes
Yd=14;T=9.4;CX=2.2*math.sin(Yd*.06);HW=21.;SW=3.5      # half width of crest, half width of spillway
ARC=lambda u:Yd+3.2*(1-u*u)-1.
def simple(name,c,ro=.6,met=0.,em=None):
    m=bpy.data.materials.new(name);b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=met
    return m
class Kit:
    """collects boxes, tubes and quads by material, then makes one object for each"""
    def __init__(s):s.d={}
    def add(s,k,V,F):v,f=s.d.setdefault(k,([],[]));o=len(v);v+= [tuple(map(float,q)) for q in V];f+=[tuple(i+o for i in q) for q in F]
    def box(s,k,c,ax,ay,hx,hy,z0,z1,tx=1.,ty=1.):
        c=np.array(c[:2],float);ax=np.array(ax);ay=np.array(ay);V=[]
        for z,a,b in((z0,hx,hy),(z1,hx*tx,hy*ty)):
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):p=c+ax*i*a+ay*j*b;V.append((p[0],p[1],z))
        s.add(k,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def tube(s,k,P,r,n=8):
        P=np.array(P,float);V=[];F=[]
        for i,p in enumerate(P):
            d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];d/=np.linalg.norm(d)+1e-9;a=np.cross(d,[0,0,1.]) if abs(d[2])<.95 else np.cross(d,[1.,0,0]);a/=np.linalg.norm(a);b=np.cross(d,a)
            for j in range(n):t=j/n*2*math.pi;V.append(p+r*(a*math.cos(t)+b*math.sin(t)))
        for i in range(len(P)-1):
            for j in range(n):F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        s.add(k,V,F)
    def out(s,sc,mats,smooth=()):
        for k,(V,F) in s.d.items():
            me=bpy.data.meshes.new(k);me.from_pydata(V,[],F);me.validate();me.materials.append(mats[k]);me.update()
            if k in smooth:me.shade_smooth()
            sc.collection.objects.link(bpy.data.objects.new(k,me))
def at(x):
    """point on the crest line for offset x from the middle, with along and downstream directions"""
    u=x/HW;t=np.array([1.,-6.4*u/HW]);t/=np.linalg.norm(t);return np.array([CX+x,ARC(u)]),t,np.array([t[1],-t[0]])
def prof(z):
    """how far the downstream face stands out from the crest line at height z"""
    return .5+np.clip(T-1.3-z,0,None)**1.28*.30
def surf(s,name,V,F,col,rough,bump=.03,sc=7.):
    me=bpy.data.meshes.new(name);V=np.asarray(V,'f4');F=np.asarray(F,'i4');me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype='i4'));me.update(calc_edges=True);me.shade_smooth()
    a=me.attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([col,np.ones((len(V),1))],1).astype('f4').ravel())
    m=bpy.data.materials.new(name);t=nt(m);N=t.nodes;L=t.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.3;q=N.new('ShaderNodeAttribute');q.attribute_name='col';co=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.7;L.new(co.outputs['Object'],n.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=.86;mr.inputs[4].default_value=1.12;L.new(n.outputs[0],mr.inputs[0]);v=N.new('ShaderNodeVectorMath');v.operation='SCALE';L.new(q.outputs['Color'],v.inputs[0]);L.new(mr.outputs[0],v.inputs[3]);L.new(v.outputs[0],b.inputs['Base Color']);bb=N.new('ShaderNodeBump');bb.inputs['Distance'].default_value=bump;L.new(n.outputs[0],bb.inputs['Height']);L.new(bb.outputs[0],b.inputs['Normal'])
    me.materials.append(m);o=bpy.data.objects.new(name,me);s.sc.collection.objects.link(o);return o
def quads(nz,nx):i=np.arange(nz*nx).reshape(nz,nx);return np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
CREST=7.35;XG=np.linspace(-SW,SW,6)   # five gate bays
def structure(s,lev,spill,ph):
    c_,up=None,None;xs=np.linspace(-HW,HW,1900);zs=np.concatenate([np.linspace(-3.2,T-1.3,520),np.linspace(T-1.3,T,60)[1:]]);XX,ZZ=np.meshgrid(xs,zs);u=XX/HW;ta=-6.4*u/HW;ln=np.hypot(1,ta);nx_,ny_=ta/ln,-1/ln
    in_s=np.abs(XX)<SW+.28;bw=2.1;bi=np.floor(XX/bw+.5);bd=np.abs(XX/bw+.5-np.floor(XX/bw+.5)-0);bd=np.minimum(bd,1-bd)*bw;lf=.56;lo=np.abs((ZZ/lf)%1-.5);ld=(.5-lo)*lf
    r=np.random.default_rng(6);tone=r.uniform(.90,1.09,(64,48));li=np.clip(((ZZ+4)/lf).astype(int),0,47);to=tone[(bi.astype(int)+32)%64,li]
    gr=np.exp(-(bd/.045)**2);gl=np.exp(-(ld/.022)**2);P=prof(ZZ)-gr*.07-gl*.018
    V=np.stack([CX+XX+nx_*P,ARC(u)+ny_*P,ZZ],-1)
    st=fbm(XX*2.6,ZZ*.16+3,6);st2=fbm(XX*.7+9,ZZ*.10,5);big=fbm(XX*.35+4,ZZ*.35,5);col=lin((196,190,176))*np.ones(XX.shape+(3,));col=col*(to*(.80+.42*big))[...,None]
    drip=sm(.50,.72,st)*sm(T,T-3.5,ZZ)*.55+sm(.52,.70,st2)*.25;col=col*(1-.62*np.clip(drip,0,1))[...,None];lime=sm(.60,.74,fbm(XX*3.4+20,ZZ*.13,5))*.45;col=bl(col,lin((222,218,206)),lime);col=col*(1-.60*gr-.0)[...,None]*(1-.34*gl)[...,None]
    leak=np.exp(-(bd/.16)**2)*sm(.42,.62,fbm(bi*7.3+.5,ZZ*.5,3))*.5;col=col*(1-leak*.7)[...,None];moss=sm(3.4,-.6,ZZ+(big-.5)*5)*.55;col=bl(col,lin((92,98,70)),moss);col=col*(1-.30*sm(T-.45,T-.30,ZZ)*0)[...,None]
    keep=~in_s;F=quads(*XX.shape);ok=keep.ravel()[F].all(1);surf(s,'face',V.reshape(-1,3),F[ok],col.reshape(-1,3),.88,.05)
    K=Kit()
    # body behind the face, the crest road and the upstream side
    n=90
    def strip(k,x0,x1,pu,pd,z,z2=None,m=None):
        q=np.linspace(x0,x1,m or max(2,int((x1-x0)/.5)+1));V=[];Fq=[]
        for i,x in enumerate(q):
            p,t,d=at(x);a=p-d*pu;b=p+d*pd;z2_=z if z2 is None else z2;V+=[(a[0],a[1],z),(b[0],b[1],z),(a[0],a[1],z2_),(b[0],b[1],z2_)]
            if i:o=i*4;Fq+=[(o-4,o,o+1,o-3),(o-2,o-1,o+3,o+2),(o-4,o-2,o+2,o),(o-3,o+1,o+3,o-1)]
        L=len(V);Fq+=[(0,1,3,2),(L-4,L-2,L-1,L-3)];K.add(k,V,Fq)
    strip('conc',-HW,HW,.55,-.1,-4,T-.05);strip('asph',-HW-1.2,HW+1.2,.48,.46,T-.02,T+.03)
    for a,b in((.62,-.50),(-.44,.56)):strip('pale',-HW-1.2,HW+1.2,a,b,T-.22,T+.20)
    strip('line',-HW-1.2,HW+1.2,.012,.012,T+.032,T+.036)
    strip('pale',-HW,HW,-.46,.66,T-.52,T-.20)                 # overhanging lip on the face
    for x in np.arange(-HW+.6,HW,1.05):                       # brackets under the lip
        if abs(x)>SW+.4:p,t,d=at(x);K.box('pale',p+d*.53,t,d,.08,.10,T-.86,T-.50)
    for x in np.arange(-HW+1,HW,2.1):                         # lamps
        p,t,d=at(x);q=p-d*.53;K.tube('steel',[(q[0],q[1],T),(q[0],q[1],T+.95),(q[0]+d[0]*.26,q[1]+d[1]*.26,T+1.02)],.022,6);K.box('lamp',q+d*.30,t,d,.035,.09,T+.99,T+1.03)
    for x,kc,sd in((-14.2,'car1',1),(-8.6,'car2',-1),(7.3,'car3',1),(12.9,'car1',-1),(16.6,'car2',1)):
        p,t,d=at(x);q=p+d*.22*sd;K.box('car'+kc[-1],q,t,d,.25,.105,T+.07,T+.17);K.box('glass',q,t,d,.15,.095,T+.17,T+.26,.75,.85)
    # spillway: curved sill, chute, piers, gates, walls
    zc=np.linspace(0,1,420);zt=CREST+.0;zz=zt-zc**1.25*(zt+.30);pc=.15+np.clip(zt-zz,0,None)**.62*.95+np.clip(zt-zz,0,None)*.30;flip=sm(.86,1.,zc);zz=zz+flip*.55;pc=pc+flip*.5
    xc=np.linspace(-SW,SW,420);A,Bq=np.meshgrid(xc,np.arange(420));uu=A/HW;Zs=zz[:,None]*np.ones_like(A);Ps=pc[:,None]*np.ones_like(A);Vc=np.stack([CX+A,ARC(0)-Ps,Zs],-1);cc=lin((186,181,168))*np.ones(A.shape+(3,));cc=cc*(.72+.5*fbm(A*2.2,Bq*.015,6))[...,None];j=np.exp(-((np.abs((Bq/42)%1-.5)-.5)/.012)**2);cc=cc*(1-.35*j)[...,None];cc=bl(cc,lin((104,106,86)),sm(.50,.70,fbm(A*3+5,Bq*.006,5))*.55);surf(s,'chute',Vc.reshape(-1,3),quads(420,420),cc.reshape(-1,3),.8,.03)
    K.box('conc',(CX,ARC(0)+.35),(1,0),(0,1),SW+.3,.4,-4,CREST)
    for i,x in enumerate(XG):
        w=.17 if 0<i<5 else .30;y=ARC(0);K.box('pale',(CX+x,y-.25),(1,0),(0,1),w,1.15,CREST-1.9,T-.15);K.box('pale',(CX+x,y-1.55),(1,0),(0,1),w,.28,CREST-3.0,T-1.1,1,.35)
        K.box('pale',(CX+x,y-.35),(1,0),(0,1),.20,.34,T+.1,T+1.05);K.box('dark',(CX+x,y-.35),(1,0),(0,1),.27,.43,T+1.05,T+1.16)  # hoist houses
        K.box('glass',(CX+x,y-.70),(1,0),(0,1),.11,.01,T+.5,T+.85)
    K.box('pale',(CX,ARC(0)-.62),(1,0),(0,1),SW+.3,.13,T+.62,T+.78);K.tube('steel',[(CX-SW-.3,ARC(0)-.76,T+.98),(CX+SW+.3,ARC(0)-.76,T+.98)],.014,5)
    op=(0,.0,0,0,0) if not spill else (.0,.55,.55,.55,.0)
    for i in range(5):                                        # curved steel gates
        a,b=XG[i]+.17,XG[i+1]-.17;R=1.9;yc=ARC(0)-1.55;z0=CREST+.35;lift=op[i];g=np.linspace(-.34,.62,14)+lift/R*1.0;V=[];Fq=[]
        for k,th in enumerate(g):
            for x in(a,b):V.append((CX+x,yc+R*math.cos(th)-.22,z0+.1+R*math.sin(th)))
            if k:o=k*2;Fq.append((o-2,o-1,o+1,o))
        K.add('gate',V,Fq)
        for th in g[1::4]:K.box('gate',(CX+(a+b)/2,yc+R*math.cos(th)-.27),(1,0),(0,1),(b-a)/2,.05,z0+.06+R*math.sin(th),z0+.15+R*math.sin(th))
        for x in(a+.14,b-.14):K.tube('gate',[(CX+x,yc+.05,z0+.1),(CX+x,yc+R*math.cos(g[4])-.25,z0+.1+R*math.sin(g[4]))],.035,6);K.tube('gate',[(CX+x,yc+.05,z0+.1),(CX+x,yc+R*math.cos(g[10])-.25,z0+.1+R*math.sin(g[10]))],.035,6)
    for sg in(-1,1):                                          # training walls beside the chute
        V=[];Fq=[];x0=CX+sg*(SW+.02);x1=CX+sg*(SW+.34)
        for k in range(0,420,12):
            z=zz[k];y=ARC(0)-pc[k];V+=[(x0,y,z-.7),(x0,y-.14,z+.62),(x1,y-.14,z+.62),(x1,y+.3,z-2.2)]
            if k:o=(k//12)*4;Fq+=[(o+i-4,o+(i+1)%4-4,o+(i+1)%4,o+i) for i in range(4)]
        K.add('pale',V,Fq)
        K.box('pale',(CX+sg*(SW+.3),5.2),(1,0),(0,1),.22,3.9,-1.6,.95)      # basin walls
        K.box('pale',(CX+sg*(SW+.3),8.6),(1,0),(0,1),.24,.75,-1.6,1.25)
    K.box('pale',(CX,1.6),(1,0),(0,1),SW,.18,-1.2,-.62)
    # intake towers on the lake side
    for x in(7.6,9.6,11.6):p,t,d=at(x);q=p-d*1.15;K.box('pale',q,t,d,.42,.55,-1,T+.05);K.box('wall',q,t,d,.38,.46,T+.05,T+.95);K.box('roof',q,t,d,.46,.55,T+.95,T+1.06);K.box('glass',q+d*.47,t,d,.20,.01,T+.35,T+.70)
    # lift tower with windows
    p,t,d=at(-6.1);K.box('pale',p+d*.95,t,d,.46,.5,2.4,T+1.35);K.box('dark',p+d*.95,t,d,.54,.58,T+1.35,T+1.46)
    for z in np.arange(3.2,T+1,1.0):K.box('glass',p+d*1.455,t,d,.10,.012,z,z+.45)
    # penstocks down to the powerhouse
    px,py,pz=CX+9.3,5.1,1.25;PH=(px,py,pz)
    for i,x in enumerate((7.6,9.6,11.6)):
        L=[]
        for z in np.linspace(6.4,2.5,14):p,t,d=at(x);f=p+d*(prof(z)+.30);L.append((f[0]-(x-7.6)*.0,f[1],z))
        e=(px-2.1+i*2.1,py+1.15,pz+.55);a=np.array(L[-1]);L+=[tuple(a*(1-k)+np.array(e)*k+np.array([0,0,-.25*math.sin(k*math.pi)])) for k in(.3,.6,.85,1)];p,t,d=at(x);f=p+d*(prof(6.4)-.1);L=[(f[0],f[1],6.55)]+L;K.tube('pipe',L,.30,16)
        for k in range(2,len(L)-1,2):
            q=np.array(L[k]);w=np.array(L[k+1])-np.array(L[k-1]);w/=np.linalg.norm(w);K.tube('ring',[q-w*.05,q+w*.05],.345,16)
    X1,Y1=(1,0),(0,1);K.box('conc',(px,py-.1),X1,Y1,3.9,1.75,-2.5,pz);K.box('wall',(px,py),X1,Y1,3.3,1.05,pz,pz+1.45);K.box('roof',(px,py),X1,Y1,3.42,1.17,pz+1.45,pz+1.58);K.box('wall',(px+2.3,py),X1,Y1,.9,.95,pz+1.58,pz+2.0);K.box('roof',(px+2.3,py),X1,Y1,.98,1.03,pz+2.0,pz+2.08)
    for i in range(9):K.box('glass',(px-2.85+i*.71,py-1.055),X1,Y1,.22,.012,pz+.55,pz+1.25);K.box('pale',(px-3.2+i*.8,py-1.08),X1,Y1,.05,.05,pz,pz+1.45)
    for i in range(3):K.box('glass',(px-3.305,py-.6+i*.6),X1,Y1,.012,.18,pz+.5,pz+1.2);K.box('dark',(px-2.1+i*2.1,py-1.86),X1,Y1,.48,.02,-.6,.28)
    for i in range(3):K.box('steel',(px-2.1+i*2.1,py-1.42),X1,Y1,.30,.17,pz,pz+.42);[K.tube('dark',[(px-2.1+i*2.1+o,py-1.42,pz+.42),(px-2.1+i*2.1+o,py-1.42,pz+.66)],.03,6) for o in(-.17,0,.17)]
    s.ph=PH;return K
MATS=lambda:dict(conc=simple('conc',(178,172,158),.9),pale=simple('pale',(200,195,182),.85),asph=simple('asph',(74,74,76),.9),line=simple('line',(226,222,206),.7),steel=simple('steel',(150,156,160),.4,.7),lamp=simple('lamp',(240,238,226),.4),gate=simple('gate',(126,58,44),.55,.2),dark=simple('dark',(62,66,70),.6),glass=simple('glass',(28,42,54),.08),wall=simple('wall',(208,200,182),.8),roof=simple('roof',(104,110,114),.6),pipe=simple('pipe',(190,196,196),.38,.35),ring=simple('ring',(120,126,128),.5,.4),car1=simple('car1',(196,48,40),.3),car2=simple('car2',(238,238,236),.3),car3=simple('car3',(44,84,140),.3),white=simple('white',(236,242,244),.5))
def foamy(s,name,V,nz,nx,a,wh):
    """white water: alpha and whiteness per point"""
    V=np.asarray(V,'f4').reshape(-1,3);F=quads(nz,nx);ok=(a.ravel()[F]>.02).any(1);col=lin((70,118,124))*(1-wh[...,None])+np.array([.86,.91,.93])*wh[...,None];o=surf(s,name,V,F[ok],col.reshape(-1,3),.35,.05,9.);me=o.data;t=me.attributes.new('al','FLOAT','POINT');t.data.foreach_set('value',a.astype('f4').ravel());m=me.materials[0];N=m.node_tree.nodes;q=N.new('ShaderNodeAttribute');q.attribute_name='al';m.node_tree.links.new(q.outputs['Fac'],N['Principled BSDF'].inputs['Alpha']);return o
def dam(v,ph=0.,**k):
    s=Scene(el=38,az=-128,**k);X,Y=s.grid(-44,44,-46,90,1150,1500);c=2.2*np.sin(Y*.06);x=np.abs(X-c);n=fbm(X*.12,Y*.12,6)-.5;h=15*np.clip((x+n*4)/22,0,1.4)**1.7+rid(X*.05+2,Y*.05,7)*6*sm(6,22,x)+Y*.035-.4+fbm(X*.7,Y*.7,5)*.3+rid(X*.03,Y*.03,7)*18*sm(60,90,Y)*sm(2,16,x);d=x;h=mix(h,-.75+Y*.035,np.exp(-(d/1.25)**4));h=erode(h,s.cell,12);on=v>.05;lev=mix(0,8.2,sm(.08,1,v))+.2;xl=X-CX
    road=np.zeros(X.shape);tr=road*0
    if on:
        bx=np.hypot(np.clip(xl-13.2,0,99),np.clip(np.abs(Y-1.5)-6.,0,99));h=np.where((xl>4.3)&(Y<9.2),np.minimum(h,1.25+12*sm(7.5,4.4,xl)+12*sm(6.8,9,Y)+bx*.95+(n+.0)*1.2*sm(0,2,bx)),h);from scipy.ndimage import gaussian_filter as GF;wm=sm(4,7,xl)*sm(26,20,xl)*sm(8,4,Y)*sm(-22,-15,Y);h=mix(h,GF(h,(15,18)),wm)
        # basin, platform for the powerhouse, outflow channel, access road
        ba=sm(SW+.55,SW+.15,np.abs(xl))*sm(-1.,.6,Y)*sm(14,12,Y);h=mix(h,-1.3,ba);ou=sm(1.2,-2.5,Y)*sm(-12,-3,Y);wd=mix(1.7,SW,sm(-9,.5,Y));h=np.where(Y<1.5,np.minimum(h,mix(h,-.9+Y*.035,sm(wd+.9,wd-.2,d)*sm(-13,-7,Y))),h)
        pf=sm(4.9,4.1,np.abs(xl-9.3))*sm(1.6,2.4,Y)*sm(9.5,8.3,Y);h=mix(h,1.22,pf);tr=sm(3.1,2.5,np.abs(xl-9.3+np.clip(2.8-Y,0,9)*1.25))*sm(3.5,3.,Y)*sm(-3.6,-2.6,Y);h=mix(h,np.minimum(h,-.75),tr)
        h=mix(h,np.maximum(h,T-.03),sm(HW-1.6,HW-.3,np.abs(xl))*sm(HW+5,HW+1.5,np.abs(xl))*sm(2.6,1.0,np.abs(Y-ARC(np.clip(xl/HW,-1,1)))))
        ry=-.5-9*sm(12,30,xl);rz=np.abs(Y-(3.2+.10*(xl-13)))-.42;road=sm(.25,0,rz)*sm(12.5,13.5,xl)*sm(40,30,xl);hx=erode(h,s.cell,30)
    sl,_,_=s.slope(h);col=green(X,Y);col=bl(col,rock(X,Y,h,.8),sm(.8,1.3,sl+n*.5));rng2=np.random.default_rng(3);ya=ARC(np.clip(xl/HW,-1,1))
    if on:
        col=bl(col,lin((170,152,122)),(Y>ya)*sm(lev+.9,lev+.2,h)*.9);ab=sm(1.6,.5,np.abs(Y-ya+prof(np.clip(h,-2,T))*.55)-1.6)*(h<T+1.6);col=bl(col,rock(X,Y,h,.2),ab*.85);col=bl(col,lin((150,146,136)),np.maximum(pf,ba));col=bl(col,lin((146,134,112)),tr*.9);col=bl(col,lin((140,128,108)),sm(3.2,1.5,np.abs(xl)-SW)*sm(-7,-1,Y)*sm(12,9,Y)*.7)
    s.land(h,col,fine=3.2,bump=1.4);riv=-.38+Y*.035;nearw=(d<2.6)|((Y<14)&on&((np.abs(xl)<SW+.1)&(Y>.5)|(Y<1.5)&(d<5.5)|(tr>.05)));hr=np.where((Y>ya-1)&on,60,h);fo=None
    if on:
        pw=1. if v>.3 else 0.;q=sm(8.,-15,Y)*0;wx=(fbm(X*.9,Y*.9,4)-.5)*3;f=fbm(X*3.2+wx,Y*1.9+wx+ph*3.,7);f2=fbm(X*3.2+wx+40,Y*1.9+wx+(ph-1)*3.+40,7);f=f*(1-ph)+f2*ph;sp=1. if v>.8 else 0.;amp=np.exp(-np.clip(7.-Y,0,99)/8.)*sp*sm(SW+.9,SW-.4,np.abs(xl)*sm(-14,2,Y)+d*(1-sm(-14,2,Y)));fo=np.clip(sm(.60-.46*amp,1.0-.38*amp,f)*np.minimum(1,amp*1.5),0,1);tf=np.exp(-np.hypot(xl-7.0,(Y-2.2)*1.6)/3.2)*pw*.9+tr*.35*pw;fo=np.maximum(fo,sm(.60-.30*tf,1.-.30*tf,f)*np.minimum(1,tf*1.3))*(d<9)
    s.water(np.where(nearw,hr,60),np.where(Y<14,np.minimum(riv,-.28),riv) if on else riv,k=1.8,wave=.5,ws=1.8,foam=fo)
    if on:
        s.water(np.where(Y>ya+.3,h,60),lev,deep=(12,58,70),shal=(70,140,134),k=.7,wave=.22,ws=1.)
        K=structure(s,lev,v>.8,ph);kx,kz=300,520
        if v>.8:                                              # falling water from three open gates
            q=np.linspace(0,1,kz);z=CREST-q**1.25*(CREST+.30);pc=.15+np.clip(CREST-z,0,None)**.62*.95+np.clip(CREST-z,0,None)*.30;fl=sm(.86,1,q);z=z+fl*.55+.10;pc=pc+fl*.5+.10;xa=np.linspace(XG[1]-.35,XG[4]+.35,kx);A,Q=np.meshgrid(xa,q);tv=np.cumsum(np.hypot(np.gradient(z),np.gradient(pc)));tv=tv/tv[-1]*9;S_=tv[:,None]
            g=lambda p,o:fbm(A*3.1+o,(S_-p*2.6)*.55+o,6);f=g(ph,0)*(1-ph)+g(ph-1,40)*ph;wi=sm(0,.22,A-(XG[1]+.15)+Q*.45)*sm(0,.22,(XG[4]-.15)-A+Q*.45);pi=np.ones_like(A)
            for xx in XG[2:4]:pi=pi*(1-np.exp(-((A-xx)/(.20))**2)*sm(.34,.10,Q))
            wh=np.clip(sm(.05,.45,Q)*.75+sm(.35,.65,f)*.6,0,1);al=np.clip(wi*pi*(.55+1.0*sm(.28,.55,f)),0,1);off=.05+.12*f*Q
            foamy(s,'fall',np.stack([CX+A,ARC(0)-pc[:,None]-off,z[:,None]+off*.5],-1),kz,kx,al,wh)
            # the water leaves the lip in an arc and lands in the basin
            kz2=160;q=np.linspace(0,1,kz2);y0=ARC(0)-pc[-1]-.1;z0=z[-1];A,Q=np.meshgrid(xa,q);f=fbm(A*2.6,(Q*3-ph*2.6)*.55+7,6)*(1-ph)+fbm(A*2.6+40,(Q*3-(ph-1)*2.6)*.55+47,6)*ph;yy=y0-2.7*Q;zq=z0+.55*Q-1.35*Q**2+.10;wi=sm(0,.5,A-xa[0])*sm(0,.5,xa[-1]-A);al=np.clip(wi*(.95-.35*Q)*sm(.22,.55,f+.18*(1-Q)),0,1);foamy(s,'jet',np.stack([CX+A,yy-.25*f,zq+.4*(f-.5)],-1),kz2,kx,al,np.clip(.75+.5*f,0,1))
            r=np.random.default_rng(5)
            for i in range(26):                                # boiling foam where it lands
                bx,by=CX+r.uniform(-2.3,2.3),y0-2.6+r.uniform(-1.6,1.1);rr=r.uniform(.22,.55);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1,location=(bx,by,-.42));o=bpy.context.object;o.scale=(rr*1.5,rr*1.2,rr*(.55+.25*math.sin(6.283*(ph+i*.31))));vv=np.zeros(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',vv);vv=vv.reshape(-1,3);vv*=(1+.55*(fbm(vv[:,0]*2.2+i*3,vv[:,1]*2.2+vv[:,2]*1.7+math.sin(6.283*ph)*.25,4)-.45))[:,None];o.data.vertices.foreach_set('co',vv.ravel());o.data.materials.append(bpy.data.materials.get('mist_') or simple('mist_',(228,238,242),.7));o.data.shade_smooth()
        # pylons and wires up the right bank
        hh=lambda a,b:float(h[int((b+46)/136*1499),int((a+44)/88*1149)]);py=[(CX+15.6,3.,3.2),(CX+21.5,-3.,3.4),(CX+29,-10,3.4)];pr=[[(s.ph[0]-.17+o*.17+2.1,s.ph[1]-1.42,s.ph[2]+.66)]*2 for o in(0,1,2)]
        pr=[(s.ph[0]+2.1+o,s.ph[1]-1.42,s.ph[2]+.66) for o in(-.17,0,.17)]
        for a,b,ht in py:
            z=hh(a,b);w=.42
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):K.tube('steel',[(a+i*w,b+j*w,z-.3),(a+i*.09,b+j*.09,z+ht*.72),(a,b,z+ht)],.026,4)
            for e in range(5):
                za,zb=z+ht*.72*e/5,z+ht*.72*(e+1)/5;wa,wb=mix(w,.09,e/5),mix(w,.09,(e+1)/5)
                for i,j,i2,j2 in((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):K.tube('steel',[(a+i*wa,b+j*wa,za),(a+i2*wb,b+j2*wb,zb)],.014,3)
            K.tube('steel',[(a-.75,b-.35,z+ht*.78),(a+.75,b+.35,z+ht*.78)],.03,4);now=[(a+o*.7,b+o*.33,z+ht*.74) for o in(-1,0,1)]
            for p0,p1 in zip(pr,now):K.tube('dark',[tuple(np.array(p0)*(1-t)+np.array(p1)*t-np.array([0,0,.55*math.sin(t*math.pi)])) for t in np.linspace(0,1,12)],.010,3)
            pr=now
        K.out(s.sc,MATS(),smooth=('pipe','ring'))
    P=[];hs=[]
    for i in range(400):
        px,pyy=rng2.uniform(-9,9),rng2.uniform(Yd+5,Yd+26);ii=int((px+44)/88*1149);jj=int((pyy+46)/136*1499)
        if 1.8<abs(px-2.2*math.sin(pyy*.06))<7.5 and sl[jj,ii]<.55 and all((px-a)**2+(pyy-b)**2>4 for a,b,_ in P):P.append((px,pyy,h[jj,ii]+.12))
    P=P[:26];s.scatter(houses(),P,np.full(len(P),1.),seed=2) if lev<7 or not on else None;den=sm(.95,.6,sl)*sm(.38,.54,fbm(X*.12+3,Y*.12+8,5))*(d>3)*(h>np.where((Y>Yd-3)&on,lev+.8,-9))
    for a,b,_ in P:den=den*((X-a)**2+(Y-b)**2>1.8)
    if on:den=den*((Y>ya+2.)|(Y<ya-prof(np.clip(h,-2,T))-1.3)|(np.abs(xl)>HW+2))*(np.hypot(np.clip(np.abs(xl-9.3)-4,0,9),np.clip(np.abs(Y-5)-3.6,0,9))>1.)*((np.abs(xl)>SW+1.6)|(Y<-8))*(tr<.02)
    s.forest(h,den,52000,1.0,kinds=(0,1,2,3),seed=4);s.cam((-10.5,-33.5,23.5),(3.4,12,2.6),54) if on or os.environ.get("SAMECAM") else s.cam((-12,-24,21),(1.5,18,3.4),44);return s
if __name__=='__main__':
    O=sys.argv[1]+'/';W,H,sp=map(int,sys.argv[2:5]);os.makedirs(O,exist_ok=True)
    for a in sys.argv[5:]:
        v,ph=(a.split(':')+['0'])[:2];fn=O+f'dam_{v}'+('' if ':' not in a else '_p'+ph);t=time.time();s=dam(float(v),float(ph),W=W,H=H,spp=sp);print('build',round(time.time()-t,1),flush=True);r=s.sc.render
        if ':' in a:r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.40,.73,0,.69
        s.render(fn,mist=(26,120),hz=(190,208,224),hazemax=.6)
