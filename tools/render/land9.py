"""Environment: savanna food chain, forest succession, islands, soil pit, carbon coast, wildfire, change from above. python land9.py W H SPP OUT scene:value ..."""
import sys
A9=sys.argv[1:];sys.argv=['x']
from land8 import *
ARG=A9
# ---------- animals: smooth blends of tapered limbs, meshed ----------
def beast(name,parts,colour,res=.018,k=22.):
    from skimage.measure import marching_cubes
    P=[(np.array(a,float),np.array(b,float),ra,rb) for a,b,ra,rb in parts];al=np.concatenate([[p[0],p[1]] for p in P]);lo=al.min(0)-.22;hi=al.max(0)+.22;n=((hi-lo)/res).astype(int)+1;g=np.stack(np.meshgrid(*[np.linspace(lo[i],hi[i],n[i]) for i in range(3)],indexing='ij'),-1).astype('f4');s=0
    for a,b,ra,rb in P:
        d=b-a;t=np.clip(((g-a)@d)/max(d@d,1e-9),0,1);s=s+np.exp(-k*3*(np.linalg.norm(g-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)))
    f=-np.log(np.maximum(s,1e-30))/(k*3);v,fc,_,_=marching_cubes(f,0);v=v*(hi-lo)/(n-1)+lo
    me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],fc[:,::-1].tolist());me.shade_smooth();c=np.clip(colour(v[:,0],v[:,1],v[:,2]),0,1);q=me.attributes.new('col','FLOAT_COLOR','POINT');q.data.foreach_set('color',np.concatenate([c,np.ones((len(v),1))],1).astype('f4').ravel())
    m=bpy.data.materials.new(name);t=nt(m);b=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='col';t.links.new(a.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.75;b.inputs['Specular IOR Level'].default_value=.2;me.materials.append(m);me.update();return me
def legs(xf,xb,w,top,r0,r1,st=0.):
    L=[]
    for sx,s in((xf,1),(xf,-1),(xb,1),(xb,-1)):
        o=st*(1 if (sx>0)==(s>0) else -1);kx=sx+o*.4+(-.03 if sx<0 else .02);L+=[((sx,s*w,top),(kx,s*w,top*.48),r0,r1*1.15),((kx,s*w,top*.48),(sx+o,s*w,.035),r1*1.1,r1),((sx+o,s*w,.03),(sx+o+.05,s*w,.025),r1*1.1,r1)]
    return L
def fur(x,y,z,k=.35):return (1-k/2+k*(.6*vn(x*70+y*30,z*60)+.4*vn(x*24+9,z*24+y*20)))[:,None]
def lay(c,col,m):return c*(1-np.clip(m,0,1)[:,None])+lin(col)*np.clip(m,0,1)[:,None]
def gazelle(name,graze,st=.06):
    P=legs(.27,-.29,.075,.58,.045,.0155,st)+[((-.30,0,.755),(.02,0,.735),.142,.138),((.0,0,.735),(.27,0,.745),.140,.150),((-.29,.05,.72),(-.27,.07,.54),.105,.055),((-.29,-.05,.72),(-.27,-.07,.54),.105,.055),((.24,.05,.70),(.27,.065,.52),.085,.045),((.24,-.05,.70),(.27,-.065,.52),.085,.045),((-.40,0,.82),(-.455,0,.64),.018,.010)]
    if graze:N=(.50,0,.50);P+=[((.28,0,.78),N,.095,.050),(N,(.66,0,.25),.050,.044),((.66,0,.25),(.70,0,.19),.055,.048),((.70,0,.19),(.79,0,.06),.042,.022)];hx,hz,dx,dz=.645,.29,-.10,.06
    else:P+=[((.28,0,.80),(.43,0,1.05),.095,.048),((.43,0,1.09),(.49,0,1.09),.056,.050),((.49,0,1.085),(.63,0,1.02),.042,.022)];hx,hz,dx,dz=.44,1.135,-.06,.13
    for s in(1,-1):P+=[((hx,s*.026,hz),(hx+dx*.9,s*.06,hz+dz*.9),.014,.012),((hx+dx*.9,s*.06,hz+dz*.9),(hx+dx*.7,s*.05,hz+dz*1.8),.011,.005),((hx-.02,s*.045,hz-.02),(hx-.055,s*.125,hz+.01),.019,.008)]
    def col(x,y,z):
        c=np.broadcast_to(lin((150,112,64)),(len(x),3))*(.72+.5*sm(.55,.88,z))[:,None];w=(238,226,202);bd=sm(.46,.42,np.abs(x));e=.02*(vn(x*18,z*18)-.5)
        c=lay(c,w,sm(.665,.635,z+e)*bd*sm(.50,.56,z));c=lay(c,(74,48,32),sm(.035,.018,np.abs(z+e-.685-.05*x))*sm(.30,.24,np.abs(x))*sm(.05,.09,np.abs(y))*.92);c=lay(c,(188,146,98),sm(.50,.40,z)*(x<.42));c=lay(c,w,sm(-.385,-.41,x)*sm(.56,.62,z)*sm(.80,.76,z));c=lay(c,(48,34,26),sm(-.435,-.45,x)*sm(.76,.70,z));c=lay(c,(52,40,32),(z>hz+.035)*sm(.14,.10,np.abs(x-hx)));c=lay(c,(52,40,34),sm(.045,.025,z)*(x<.42));return c*fur(x,y,z)
    return beast(name,P,col,.014,30.)
def jackal(name,st=.07):
    P=legs(.22,-.24,.055,.34,.036,.0155,st)+[((-.23,0,.445),(.0,0,.435),.082,.078),((.0,0,.435),(.21,0,.44),.080,.094),((-.23,.03,.42),(-.23,.05,.30),.062,.034),((-.23,-.03,.42),(-.23,-.05,.30),.062,.034),((.24,0,.47),(.34,0,.555),.070,.055),((.35,0,.575),(.40,0,.565),.055,.046),((.41,0,.555),(.50,0,.53),.030,.018),((-.29,0,.46),(-.40,0,.36),.028,.046),((-.40,0,.36),(-.49,0,.22),.046,.016)]+[((.345,s*.032,.61),(.332,s*.052,.695),.026,.007) for s in(1,-1)]
    def col(x,y,z):
        c=np.broadcast_to(lin((144,110,68)),(len(x),3)).copy();e=.05*(vn(x*26,z*26)-.5);sd=sm(.445,.475,z+e)*sm(.34,.24,np.abs(x+.02));c=lay(c,(70,64,60),sd*.85);c=lay(c,(196,186,172),sd*sm(.55,.72,vn(x*55,z*20+y*40))*.75);c=lay(c,(206,184,150),sm(.385,.355,z+e)*sm(.28,.2,np.abs(x))*.9);c=lay(c,(40,32,28),sm(-.44,-.47,x));c=lay(c,(30,24,22),sm(.485,.50,x));c=lay(c,(196,170,134),(x>.38)*sm(.545,.525,z)*(z>.45)*.8);return c*fur(x,y,z)
    return beast(name,P,col,.0105,38.)
def leopard(name):
    P=legs(.40,-.42,.085,.46,.070,.036,.13)+[((-.40,0,.60),(.0,0,.575),.140,.132),((.0,0,.575),(.38,0,.60),.135,.150),((-.40,.05,.57),(-.40,.085,.38),.115,.062),((-.40,-.05,.57),(-.40,-.085,.38),.115,.062),((.36,.06,.58),(.40,.085,.40),.095,.058),((.36,-.06,.58),(.40,-.085,.40),.095,.058),((.42,0,.64),(.56,0,.73),.115,.095),((.60,0,.765),(.65,0,.755),.092,.080),((.69,0,.725),(.745,0,.715),.050,.040),((-.50,0,.62),(-.72,0,.36),.040,.030),((-.72,0,.36),(-.96,0,.25),.030,.028),((-.96,0,.25),(-1.14,0,.36),.028,.026)]+[((.585,s*.062,.835),(.575,s*.078,.875),.028,.018) for s in(1,-1)]
    r=np.random.default_rng(3);S=r.uniform((-1.2,-.3,0),(.85,.3,1.),(9000,3))
    def col(x,y,z):
        c=np.broadcast_to(lin((184,136,76)),(len(x),3)).copy();c=lay(c,(228,214,186),sm(.53,.45,z)*sm(.40,.30,np.abs(x))+sm(.70,.66,z)*(x>.68)*.8);V=np.stack([x,y,z],1);d0,_=cKDTree(V).query(S);o=[]
        for q in S[d0<.02]:
            if all(np.linalg.norm(q-p)>.058 for p in o):o.append(q)
        d,_=cKDTree(np.array(o)).query(V);w=.010*(vn(x*60,z*60+y*50)-.5);b=(np.abs(x)<.44)&(z>.44)&(z<.74);c=lay(c,(150,98,50),b*sm(.026,.020,d));c=lay(c,(34,24,18),np.where(b,sm(.0075,.004,np.abs(d+w-.021)),sm(.016,.012,d+w)));c=lay(c,(70,44,40),sm(.775,.785,x));c=lay(c,(24,20,18),sm(.012,.007,np.minimum(np.linalg.norm(V-np.array([.70,.052,.775]),axis=1),np.linalg.norm(V-np.array([.70,-.052,.775]),axis=1))-.006));return c*fur(x,y,z,.25)
    return beast(name,P,col,.0095,30.)
def tuft(name,cols,n=9,h=1.,w=.04,lean=.45,seed=1,flower=None):
    r=np.random.default_rng(seed);V=[];F=[];M=[]
    for b in range(n):
        a=r.uniform(0,6.28);l=r.uniform(.55,1.)*h;R=r.uniform(0,.16);x0,y0=math.cos(a)*R,math.sin(a)*R;dx,dy=math.cos(a)*lean*l,math.sin(a)*lean*l;px,py=-math.sin(a)*w,math.cos(a)*w;i=len(V);V+=[(x0-px,y0-py,-.05),(x0+px,y0+py,-.05),(x0+dx*.35+px*.8,y0+dy*.35+py*.8,l*.6),(x0+dx*.35-px*.8,y0+dy*.35-py*.8,l*.6),(x0+dx,y0+dy,l)];F+=[(i,i+1,i+2,i+3),(i+3,i+2,i+4)];M+=[b%len(cols)]*2
        if flower and b%2==0:
            i=len(V);c=(x0+dx,y0+dy,l);q=.10
            V+=[c]+[(c[0]+math.cos(t)*q,c[1]+math.sin(t)*q,l+.035) for t in np.linspace(0,6.283,7)[:-1]];F+=[(i,i+1+j,i+1+(j+1)%6) for j in range(6)];M+=[len(cols)]*6
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F)
    for c in list(cols)+([flower] if flower else []):
        m=bpy.data.materials.new(name);b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=.6;me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(M,'i4'));me.update();return me
def put(s,me,x,y,z,sc=1.,rz=0.):o=bpy.data.objects.new('an',me);o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler=(0,0,rz);s.sc.collection.objects.link(o);return o
def boulder(s,x,y,z,r,col=(150,132,112),seed=1,sq=.7):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1,location=(x,y,z));o=bpy.context.object;me=o.data;n=len(me.vertices);v=np.empty(n*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);g=np.random.default_rng(seed)
    for _ in range(11):
        a=g.normal(size=3);a/=np.linalg.norm(a);c=g.uniform(.62,.9);e=np.clip(v@a-c,0,None);v=v-e[:,None]*a*.93
    d=fbm(v[:,0]*2.3+seed,v[:,1]*2.3+v[:,2]*1.7,5);v=v*(.88+.26*d)[:,None]*np.array([1,1,sq])*r;me.vertices.foreach_set('co',v.ravel());me.shade_smooth();me.update();m=bpy.data.materials.new('bo');t=nt(m);b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.93;b.inputs['Specular IOR Level'].default_value=.2
    a=me.attributes.new('col','FLOAT_COLOR','POINT');c=lin(col)*(.45+1.0*fbm(v[:,0]/r*3.5+seed,v[:,1]/r*3.5+v[:,2]/r*4,6))[:,None];a.data.foreach_set('color',np.concatenate([c,np.ones((n,1))],1).astype('f4').ravel());q=t.nodes.new('ShaderNodeAttribute');q.attribute_name='col';t.links.new(q.outputs['Color'],b.inputs['Base Color']);me.materials.append(m);return o
# ---------- food chain on the savanna ----------
CS=((0,-11.5,2.5),(0,12,1.15),46)
def savanna(v,**k):
    n=round(v*3);s=Scene(el=27,az=-128,clouds=.45,sunk=1.9,**k);X,Y=s.grid(-70,70,-16,210,1300,1700);h=(fbm(X*.05,Y*.05,6)-.5)*1.8*sm(-4,16,Y)+fbm(X*.9,Y*.9,5)*.10+rid(X*.012+4,Y*.012,7)*20*sm(120,190,Y);col=green(X,Y,(178,146,76),(146,132,66));col=bl(col,lin((176,128,86)),sm(.62,.70,fbm(X*.16+4,Y*.16,5))*.7);s.land(h,col,fine=5,bump=1.2);G=lambda a,b:float(h[int((b+16)/226*1699),int((a+70)/140*1299)])
    r=np.random.default_rng(3);T=[tuft(f'g{i}',c,11,1.,.022,.5,i) for i,c in enumerate((((206,172,92),(180,150,74)),((188,164,84),(150,148,66)),((222,188,112),(196,160,86))))];N=26000;yy=-9+(r.random(N)**1.7)*70;xx=r.uniform(-1,1,N)*(9+(yy+13)*.62);z=np.array([G(a,b) for a,b in zip(np.clip(xx,-69,69),yy)]);d=fbm(xx*.16+4,yy*.16,5)<.66;s.scatter(T,np.stack([xx,yy,z],1)[d],(r.uniform(.20,.42,N)*(1+.012*np.clip(yy,0,60)))[d],seed=3)
    A=[(-15,34,5.2),(17,46,6.2),(30,62,6.),(-34,60,6.4),(-6,78,6.4),(9,96,6.),(48,84,7),(-52,92,7),(-24,104,6)];s.scatter([s.kinds()[1],s.kinds()[0]],[(a,b,G(a,b)) for a,b,_ in A],np.array([c for *_,c in A]),seed=5,xy=1.45)
    for i,(a,b,q) in enumerate(((3.3,-1.4,1.05),(5.0,-.2,1.5),(2.9,-.5,.55),(6.2,-2.0,.7))):boulder(s,a,b,G(a,b)+.18*q,q,(168,142,116),i+2)
    if n>=1:
        g=[gazelle('ga',False),gazelle('gb',True),gazelle('gc',True,.02)];Q=[(-.9,1.6,0,.5),(.9,3.0,1,2.9),(-2.9,4.2,1,.2),(2.6,5.6,2,3.5),(-5.2,6.2,0,2.6),(-.6,7.6,1,.4)]
        for _ in range(60):
            a,b=r.uniform(-15,14),r.uniform(9,40)
            if all(math.hypot(a-q[0],b-q[1])>1.7 for q in Q) and len(Q)<32:Q.append((a,b,r.choice([0,1,1,2]),r.uniform(0,6.28)))
        for a,b,i,z in Q:put(s,g[i],a,b,G(a,b),.98,z)
    if n>=2:
        j=jackal('ja');[put(s,j,a,b,G(a,b)+.02,1.25,z) for a,b,z in((-3.1,-2.9,.30),(-1.9,-1.5,2.75),(-4.4,-.2,-.4))]
    if n>=3:put(s,leopard('le'),3.35,-1.45,G(3.3,-1.4)+.80,1.12,3.5)
    s.cam(*CS);s.RK=dict(mist=(25,220),hazemax=.5,ex=.32,hz=(222,212,192));return s
# ---------- succession ----------
def succ(v,**k):
    y=v;s=Scene(el=44,az=-122,clouds=.45,sunk=1.8,**k);X,Y=s.grid(-90,90,-20,230,1400,1800);h=(fbm(X*.03,Y*.03,6)-.5)*2.6*sm(-6,24,Y)+fbm(X*.8,Y*.8,5)*.14+rid(X*.014+2,Y*.014,7)*26*sm(120,200,Y);pl=np.sin(X*3.4+.5*fbm(X*.2,Y*.2,3))*.10*max(0,1-y/7);F=Y<74+6*np.sin(X*.05);h=h+pl*F;g=float(sm(1,10,y));lit=float(sm(70,130,y));soil_=lin((118,86,56))*(.6+.8*fbm(X*.9,Y*.9,6))[...,None];gr=green(X,Y,(108,132,52),(140,146,70));fl=bl(green(X,Y,(74,84,40),(96,80,48)),gr,np.full(X.shape,.25));gc=gr*(1-lit)+fl*lit;m=np.clip(sm(1-g*1.15,1-g*1.15+.25,fbm(X*.35,Y*.35,5)*1.3-.1),0,1) if g>0 else 0*X;col=np.where(F[...,None],bl(soil_,gc,m),green(X,Y,(78,104,46),(104,122,58)));s.land(h,col,fine=4,bump=1.2);G=lambda a,b:h[np.clip((np.asarray(b)+20)/250*1799,0,1799).astype(int),np.clip((np.asarray(a)+90)/180*1399,0,1399).astype(int)]
    r=np.random.default_rng(6);N=17000;yy=-9+(r.random(N)**1.6)*72;xx=r.uniform(-1,1,N)*(10+(yy+14)*.62);sz=r.uniform(.35,.8,N);u=r.random(N);W=min(1,max(0,(y-1)/9))*(1-.72*float(sm(55,115,y)));ok=u<W;T=[tuft('w1',((104,142,52),(132,156,66)),9,1.,.03,.5,1),tuft('w2',((92,128,46),(150,152,72)),9,1.,.03,.4,2)]
    fw=float(sm(2,8,y)*sm(66,30,y))
    if fw>0:T+=[tuft('f1',((96,136,50),(120,150,60)),7,1.,.025,.35,3,(250,214,60)),tuft('f2',((96,136,50),(120,150,60)),7,1.,.025,.35,4,(206,110,190)),tuft('f3',((96,136,50),(120,150,60)),7,1.,.025,.35,5,(252,250,244))]
    if ok.any():ix=np.where(r.random(N)<.34*fw,r.integers(2,5,N),r.integers(0,2,N)) if fw>0 else r.integers(0,2,N);s.scatter(T,np.stack([xx,yy,G(xx,yy)],1)[ok],sz[ok]*(1+.01*np.clip(yy,0,60))[ok],idx=ix[ok],seed=3)
    K=s.kinds();P=[];M=430;tx=r.uniform(-1,1,M);ty=-1+(r.random(M)**.8)*74;tx=tx*(9+(ty+14)*.66)
    for i in range(M):
        c=(0,0,1,2,2,2,1,0)[i%8];born=(4+r.random()*16,24+r.random()*40,38+r.random()*50)[c];die=(82+r.random()*45,999,999)[c];mx=(9.5,12,16.5)[c]*r.uniform(.8,1.15);gw=(22,44,52)[c];a=y-born
        if a>0 and y<die:P.append((tx[i],ty[i],mx*(1-math.exp(-a/gw)),{0:(2,3)[i%2],1:(1,4)[i%2],2:0}[c]))
    P=[p for p in P if not(p[1]<7 and abs(p[0])<5.5) and p[2]>.4]
    if P:P=np.array(P);s.scatter(K,np.stack([P[:,0],P[:,1],G(P[:,0],P[:,1])-.05],1),P[:,2],idx=P[:,3].astype(int),rot=np.random.default_rng(2).random(430)[:len(P)]*6.28,seed=2)
    s.forest(h,(~F)*sm(.30,.42,fbm(X*.05+3,Y*.05,5))*(Y<200),26000,11.,kinds=(0,1,2,3),seed=8);s.cam((0,-15,4.2),(0,30,6.6),52);s.RK=dict(mist=(35,230),hazemax=.42,ex=.38+.75*float(sm(70,140,y)));return s
# ---------- islands ----------
CI=((14,-100,74),(14,8,0),50);IS=[(70,38,4.6),(56,-4,6.6),(36,38,9.),(25,-15,11.5),(-7,14,16.5)]
def isles(v,**k):
    s=Scene(el=44,az=-120,clouds=.3,sunk=1.8,**k);X,Y=s.grid(-120,150,-66,330,2100,2300);n=(fbm(X*.05,Y*.05,6)-.5)*2;L=-(X+52-9*np.sin(Y*.05+.5)-7*n)*1.;L=L*.8
    for i,(a,b,r) in enumerate(IS):
        t=np.arctan2(Y-b,X-a);w=1+.16*np.sin(3*t+i*1.7)+.10*np.sin(5*t+i*2.9)+.32*n*(1-.3*(r<6));L=np.maximum(L,r*w-np.hypot(X-a,(Y-b)*1.08))
    L=L+(fbm(X*.4,Y*.4,5)-.5)*1.4;rg=rid(X*.045+1,Y*.045,7);h=np.where(L>0,.10+np.clip(L,0,3)*.13+np.clip(L-2.2,0,11)**.8*(.42+.62*rg),np.maximum(-9,L*.34));h=h+(fbm(X*.7,Y*.7,5)-.5)*.35*sm(1,3,L);sl,_,_=s.slope(h);col=bl(green(X,Y,(62,102,38),(94,124,50)),rock(X,Y,h,0,(150,138,120),(104,96,86)),sm(1.2,1.8,sl));sand=sm(1.05,.55,h);col=bl(col,lin((214,192,146)),sand);col=bl(col,lin((62,124,110)),sm(-1.0,-2.4,h)*sm(.5,.62,fbm(X*.25,Y*.25,5))*.8);s.land(h,col,fine=2.6,bump=1.);s.water(h,0.,deep=(6,60,110),shal=(70,196,196),k=.30,wave=.32,ws=.55,rough=.10,foam=np.exp(-((-h-.10+(fbm(X*.6,Y*.6,4)-.5)*.3)/.10)**2)*.7);s.forest(h,sm(.75,1.1,h)*sm(1.7,1.1,sl)*sm(.30,.42,fbm(X*.10+3,Y*.10,5)),150000,2.0,kinds=(0,1,0),seed=4);r=np.random.default_rng(2);pa=[palm(f'ip{i}',i) for i in range(3)];N=26000;x=r.uniform(-90,95,N);y=r.uniform(-60,90,N);q=h[((y+66)/396*2299).astype(int),((x+120)/270*2099).astype(int)];o=(q>.35)&(q<1.0)&(r.random(N)<.55);s.scatter(pa,np.stack([x,y,q],1)[o],r.uniform(1.6,2.6,o.sum()),seed=4);s.cam(*CI);s.RK=dict(mist=(90,420),hazemax=.5,ex=.32);return s
# ---------- soil pit ----------
def tube(s,pts,r0,r1,col,rough=.8):
    P=np.array(pts,float);n=len(P);V=[];F=[]
    for i in range(n):
        d=P[min(n-1,i+1)]-P[max(0,i-1)];d/=np.linalg.norm(d)+1e-9;a=np.cross(d,(0.13,1,.07));a/=np.linalg.norm(a)+1e-9;b=np.cross(d,a);r=r0+(r1-r0)*i/(n-1)
        for q in range(6):t=q*math.pi/3;V.append(tuple(P[i]+(a*math.cos(t)+b*math.sin(t))*r))
    for i in range(n-1):
        for q in range(6):F.append((i*6+q,i*6+(q+1)%6,i*6+6+(q+1)%6,i*6+6+q))
    me=bpy.data.meshes.new('tb');me.from_pydata(V,[],F);me.shade_smooth();m=bpy.data.materials.new('tb');b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(col),1);b.inputs['Roughness'].default_value=rough;me.materials.append(m);o=bpy.data.objects.new('tb',me);s.sc.collection.objects.link(o)
CP=((0,-28.5,2.6),(0,0,-4.3),50);HZ=(-.55,-3.1,-8.0,-12.0)
def bnd(i,x):return HZ[i]+(.10,.42,.65,.75)[i]*(np.sin(x*.55+i*2)+.6*np.sin(x*1.35+i))+(vn(x*.9+i*9,x*0+i)-.5)*(.2,.7,.9,1.1)[i]
def pit(v,**k):
    s=Scene(el=44,az=-152,clouds=.4,sunk=1.9,**k);X,Y=s.grid(-60,60,0,170,1300,1500);h=.05+(fbm(X*.12,Y*.12,5)-.5)*.5+(fbm(X*1.4,Y*1.4,4)-.5)*.12+sm(16,120,Y)*3;s.land(h,green(X,Y,(70,104,40),(104,126,56)),fine=5,bump=1.);tp=lambda x:np.interp(x,X[0],h[0]);r=np.random.default_rng(5)
    def st(x,z,n):
        f=fbm(x*1.5,z*1.5,6);g=vn(x*7,z*8)*.5+vn(x*15,z*16)*.5;b=[z-bnd(i,x) for i in range(4)];C=[lin((46,34,24))*(.5+1.*g)[...,None],lin((84,56,36))*(.5+.6*f+.5*g)[...,None],lin((126,84,54))*(.55+.7*f+.25*g)[...,None],lin((178,148,108))*(.5+.6*f+.5*g)[...,None]]
        rk_=lin((138,130,122))*(.5+.95*fbm(x*.6,z*2.2,7))[...,None];j=np.minimum(np.abs((x*.17+z*.05+.25*vn(x*.2,z*.4))%1-.5),np.abs((z*.33+x*.03+.2*vn(x*.3,z*.2+4))%1-.5));rk_=rk_*(1-.7*sm(.035,.012,j))[...,None];C.append(rk_);c=C[4]
        for i,w in((3,.25),(2,.5),(1,.45),(0,.10)):c=bl(c,C[i],sm(-w,w,b[i]+(f-.45)*w*1.6))
        mot=sm(.60,.72,fbm(x*.9+7,z*.5,5))*(b[1]<0)*(b[2]>0);c=bl(c,lin((182,128,80)),mot*.5);cr=np.abs(((x*.36+.4*vn(x*.7,z*.35))%1)-.5);c=c*(1-.45*sm(.03,.008,cr)*(b[1]<-.3)*(b[2]>.4))[...,None];return c*1.12
    s.X,s.Y=X,Y;SC.wall(s,-19,19,tp,-20,st,nx=1800,nz=1000,bump=1.6,dim=.66);boul=[]
    for i in range(150):
        x=r.uniform(-15,15);b2,b3=float(bnd(2,np.array(x))),float(bnd(3,np.array(x)));z=mix(b2+.2,b3,r.random()**.7);q=mix(.18,.75,(b2-z)/(b2-b3)*.8+.2*r.random())
        if all(math.hypot(x-a,z-c)>(q+d)*.86 for a,c,d in boul):boul.append((x,z,q))
    for i,(x,z,q) in enumerate(boul):boulder(s,x,.08,z,q,(168,152,132),i,.75)
    for i in range(16):x=r.uniform(-12,12);boulder(s,x,.02,r.uniform(-7.6,-1.),r.uniform(.10,.24),(176,160,138),i+200)
    def root(x,z,a,l,w,dp=0):
        P=[(x,-.10,z)];n=int(l/.22);A=a
        for i in range(n):A+=r.normal(0,.20)-(A+math.pi/2)*.05;x+=math.cos(A)*.22;z+=math.sin(A)*.22;P.append((x,-.10-.05*math.sin(i*.6),z));(r.random()<(.16 if dp<2 else 0)) and l>1. and root(x,z,A+r.choice([-1,1])*r.uniform(.5,1.),l*(1-i/n)*r.uniform(.4,.75),w*(1-i/n)*.6,dp+1)
        if len(P)>2:tube(s,P,w,w*.15,(214,186,146) if w<.05 else (150,112,78))
    for x in np.linspace(-14.5,14.5,48):root(x+r.uniform(-.3,.3),float(tp(x))-.1,-1.57+r.uniform(-.5,.5),r.uniform(1.6,4.2),r.uniform(.022,.042))
    for x in(-7.5,3.6,9.4):root(x,-.1,-1.57,8.5,.13)
    for x,z in((-3.4,-1.7),(6.3,-2.2),(-9.2,-2.4)):tube(s,[(x+i*.13,-.16,z+.13*math.sin(i*1.1)) for i in range(10)],.075,.05,(226,140,130),.35)
    T=[tuft(f'pg{i}',c,12,1.,.030,.45,i,fl) for i,(c,fl) in enumerate(((((92,140,48),(122,160,66)),None),(((82,126,42),(140,160,70)),None),(((92,140,48),(112,150,60)),(252,248,240))))];N=15000;y=.05+(r.random(N)**1.6)*45;x=r.uniform(-1,1,N)*(16+y*.55);z=h[np.clip(y/170*1499,0,1499).astype(int),np.clip((x+60)/120*1299,0,1299).astype(int)];s.scatter(T,np.stack([x,y,z],1),r.uniform(.6,1.35,N),idx=np.where(r.random(N)<.05,2,r.integers(0,2,N)),seed=3);s.forest(h,(Y>70)*(Y<165)*sm(.42,.5,fbm(X*.06+3,Y*.06,4)),2600,15.,kinds=(0,1,2),seed=6)
    sx=8.6;box3(s,sx,.55,.6,1.5,.10,2.6,(120,128,134),.35);cyl(s,sx,.55,1.7,7.2,.13,(176,124,70),.6);box3(s,sx,.55,7.3,1.1,.26,.24,(150,60,44),.5);s.cam(*CP);s.RK=dict(mist=(40,240),hazemax=.4,ex=.42);xs=np.linspace(-17,17,69);s.js=dict(x=xs.tolist(),b=[tp(xs).tolist()]+[bnd(i,xs).tolist() for i in range(4)]);return s
# ---------- carbon ----------
CK=((0,-62,29),(0,24,8.5),50)
def carb(v,**k):
    n=round(v*3);s=Scene(el=42,az=-128,clouds=.42,sunk=1.8,**k);X,Y=s.grid(-120,130,-54,330,1700,2000);q=(fbm(X*.045,Y*.045,6)-.5)*2;co=30+9*np.sin(Y*.045+.6)+Y*.10+q*4;L=co-X;h=np.where(L>0,.15+np.clip(L,0,5)*.16+np.clip(L-5,0,99)*.012+q*.7*sm(3,14,L),np.maximum(-7,L*.28))+fbm(X*.8,Y*.8,4)*.12;h=h+rid(X*.013+1.4,Y*.013,7)*34*sm(130,230,Y)*(L>-40)*sm(-40,10,L);sl,_,_=s.slope(h);u=(np.floor(X/8+np.floor(Y/6.5)*.41)*7+np.floor(Y/6.5)*3)%5;F=np.stack([lin(c) for c in((128,150,68),(206,184,104),(104,132,58),(164,132,88),(150,162,86))])[u.astype(int)%5]*(.7+.6*fbm(X*.7,Y*.7,5)[...,None])*(1+.09*np.sin(X*4+u))[...,None]
    cut=(-46+q*7+(0,22,36,48)[n]*0)+0*X;fx=(99,-6,-22,-34)[n];farm=(X>fx-14+q*8)*(L>4)*(Y<120) if n else 0*X;cx,cy=2.,30.;R=np.hypot((X-cx)*.95,(Y-cy)*.8)+q*3;city=(R<(0,13,19,25)[n])&(L>4) if n else np.zeros(X.shape,bool);col=bl(green(X,Y,(74,108,42),(108,128,58)),rock(X,Y,h),sm(.8,1.4,sl));col=np.where((farm>0)[...,None],F,col);col=np.where(city[...,None],lin((150,146,134))*(.75+.5*fbm(X,Y,4)[...,None]),col);gx=np.abs(X/4.6%1-.5)*4.6;gy=np.abs(Y/4.6%1-.5)*4.6;road=((gx<.3)|(gy<.3))&city;col=np.where(road[...,None],lin((108,106,104)),col);col=bl(col,lin((232,212,168)),sm(.85,.45,h)*(L<6));s.land(h,col,fine=3,bump=1.);s.water(h,0.,deep=(8,64,104),shal=(74,170,170),k=.45,wave=.36,ws=.6,foam=np.exp(-((-h-.08)/.08)**2)*.6);G=lambda a,b:float(h[int((b+54)/384*1999),int((a+120)/250*1699)]);r=np.random.default_rng(5);A=[];T_=[]
    if n:
        for i in range(-9,12):
            for j in range(-2,16):
                for a in(-1.2,1.2):
                    for b in(-1.1,1.1):
                        x,y=(i+1)*4.6+a-0*2.3,(j+1)*4.6+b;ii=int((x+120)/250*1699);jj=int((y+54)/384*1999)
                        if city[jj,ii] and not road[jj,ii] and math.hypot(x+16,y-8)>9:
                            (T_ if R[jj,ii]<(0,3,7,11)[n] and r.random()<.6 else A).append((x,y,h[jj,ii]))
        s.scatter(SC.houses(),A,np.full(len(A),.92),rot=np.where(r.random(len(A))<.5,1.5708,0.),seed=2)
        if T_:s.scatter(SC.towers(),T_,np.full(len(T_),(0,.9,1.3,1.7)[n]),rot=np.zeros(len(T_)),seed=3,xy=.72)
        px,py=-16,6;g=G(px,py);box3(s,px,py,g+1.9,9,4.6,3.8,(196,190,180));box3(s,px+2.6,py+.6,g+3.1,3.4,4.4,6.2,(170,150,132));box3(s,px-7.5,py,g+.8,4.5,6,1.6,(66,62,60),.95)
        for a in(-3.4,-1.0)[:1+(n>1)]:cyl(s,px+a,py+1.2,g,g+13,.62,(226,220,212));[cyl(s,px+a,py+1.2,g+z,g+z+1.1,.65,(196,58,48)) for z in(9.4,11.6)]
    dd=cKDTree(np.array(A+T_)[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape) if n else 99+0*X;edge=((np.minimum(np.abs((X/8+np.floor(Y/6.5)*.41)%1-.5),.5)>.47)|(np.abs((Y/6.5)%1-.5)>.47))*.35 if n else 0;den=np.where(farm>0,edge,.92*sm(.20,.32,fbm(X*.06+3,Y*.06,5)))*(L>4)*(sl<1.1)*(dd>1.6)*(1-.96*city)*(np.hypot(X+16,(Y-6)*1.2)>(9 if n else -1));s.forest(h,den,210000,2.7,kinds=(0,1,0,2),seed=4);s.cam(*CK);s.RK=dict(mist=(70,360),hazemax=.45,ex=.34);s.js=dict(g=G(-16,6));return s
# ---------- wildfire ----------
CF=((0,-24,8.5),(0,18,4.6),50)
def burn(v,**k):
    sm_=float(sm(0,.35,v)*sm(1.5,.9,v));s=Scene(el=34,az=-124,clouds=.35+.5*sm_,sunk=1.8-.75*sm_,**k);X,Y=s.grid(-80,80,-28,200,1400,1800);n=(fbm(X*.05,Y*.05,6)-.5)*2;h=n*1.4+fbm(X*.8,Y*.8,5)*.16+sm(20,110,Y)*13+rid(X*.014+2,Y*.014,7)*14*sm(90,170,Y);th=np.clip(.10+.62*(.5+.5*X/np.maximum(20,(Y+30)*.62))*1.0+.20*n+(fbm(X*.4,Y*.4,4)-.5)*.10+.08,.06,.93);b=sm(-.02,.05,v-th);sl,_,_=s.slope(h);g=bl(green(X,Y,(78,106,44),(120,124,60)),rock(X,Y,h),sm(.9,1.4,sl));ash=lin((34,29,27))*(.5+1.*fbm(X*.7,Y*.7,6))[...,None];ash=bl(ash,lin((150,144,138)),sm(.60,.70,fbm(X*.35+5,Y*.35,5))*.55);col=bl(g,ash,b);em=(np.exp(-((v-th-.02)/.012)**2)*sm(.50,.66,fbm(X*2.2,Y*2.2,4)))[...,None]*np.array([1.,.17,.015])*1.5 if .02<v<.98 else None;s.land(h,col,fine=4,bump=1.2,emis=em)
    G=lambda a,c:h[np.clip((c+28)/228*1799,0,1799).astype(int),np.clip((a+80)/160*1399,0,1399).astype(int)];TH=lambda a,c:th[np.clip((c+28)/228*1799,0,1799).astype(int),np.clip((a+80)/160*1399,0,1399).astype(int)];r=np.random.default_rng(9);N=5200;y=-9+r.random(N)**.8*175;x=r.uniform(-1,1,N)*(11+(y+24)*.60);x=np.clip(x,-79,79);keep=~((y<4)&(np.abs(x)<5));x,y=x[keep],y[keep];o=np.argsort(y);x,y=x[o],y[o];pt=[];
    for a,c in zip(x,y):
        if c>45 or all((a-p)**2+(c-q)**2>(2.0+.02*c)**2 for p,q in pt[-260:]):pt.append((a,c))
    pt=np.array(pt);r=np.random.default_rng(4);m=len(pt);H=r.uniform(5.2,8.4,m);kd=r.integers(0,4,m);ro=r.random(m)*6.28;t=TH(pt[:,0],pt[:,1]);P=np.stack([pt[:,0],pt[:,1],G(pt[:,0],pt[:,1])-.1],1);bu=v>t+.01;K=s.kinds()
    import bmesh
    D=[]
    for me in K[:4]:
        q=me.copy();lf={i for i,z in enumerate(me.materials) if any(nn.type=='HUE_SAT' for nn in z.node_tree.nodes)};b_=bmesh.new();b_.from_mesh(q);bmesh.ops.delete(b_,geom=[f for f in b_.faces if f.material_index in lf],context='FACES');b_.to_mesh(q);b_.free();mt=bpy.data.materials.new('ch');bb=nt(mt).nodes['Principled BSDF'];bb.inputs['Base Color'].default_value=(.018,.015,.014,1);bb.inputs['Roughness'].default_value=.85;q.materials.clear();[q.materials.append(mt) for _ in range(6)];D.append(q)
    for A,w in((K[:4],~bu),(D,bu)):
        if w.any():s.scatter(A,P[w],H[w],idx=kd[w],rot=ro[w],seed=1)
    s.cam(*CF);f=pt[:,1]<48;s.js=dict(t=[[round(float(q),2) for q in(P[i][0],P[i][1],P[i][2],t[i],H[i])] for i in np.where(f)[0]]);z=sm_;s.RK=dict(mist=(28,190),hazemax=.42+.38*z,ex=.36-.06*z,hz=tuple(mix(np.array((196,212,226)),np.array((186,164,146)),z)));return s
# ---------- change from above ----------
def chg(v,**k):
    o=v>.5;s=Scene(el=(58,38)[o],az=(-140,-125)[o],clouds=0,sunk=1.8,**k);X,Y=s.grid(-70,70,-46,46,1900,1300);n=(fbm(X*.04,Y*.04,6)-.5)*2;h=n*4+fbm(X*.8,Y*.8,4)*.12;cx=-34+7*np.sin(Y*.07)+n*4;d=np.abs(X-cx);h=np.where(d<6,mix(h,-1.,np.exp(-(d/2.6)**4)),h);u=(np.floor(X/13)*7+np.floor(Y/10+np.floor(X/13)*.37)*3)%5;val=(X<-12+n*8);C=((118,148,62),(150,166,78),(110,140,58),(134,150,70),(126,156,66)) if not o else ((126,146,66),(196,174,112),(132,138,70),(160,124,86),(136,146,74));F=np.stack([lin(c) for c in C])[u.astype(int)%5]*(.75+.5*fbm(X*.6,Y*.6,5)[...,None])*(1+.07*np.sin(X*4+u))[...,None];col=np.where(val[...,None],F,green(X,Y,(70,92,38),(92,104,48) if not o else (116,96,52)));road=np.abs(Y+8-7*np.sin(X*.05)-n*2)<.65;col=np.where((road&(d>3))[...,None],lin((176,166,148)),col);e=(fbm(X*.35,Y*.35,5)-.5)*5;cutp=(np.abs((X-27)*.96+(Y-13)*.28)<14.5+e)&(np.abs((Y-13)*.96-(X-27)*.28)<9.5+e)
    if o:col=np.where(cutp[...,None],lin((168,132,98))*(.6+.8*fbm(X*.9,Y*.9,6)[...,None])*(1+.14*np.sin((X*.96+Y*.28)*2.4))[...,None],col)
    s.land(h,col,fine=3,bump=.9);s.water(np.where(d<6,h,9),-.25,deep=(30,74,84),shal=(86,122,104),k=1.2,wave=.2,ws=1.);seasonal(s,1,.62 if o else 0,0,0);edge=(np.abs((X/13)%1-.5)>.475)|(np.abs((Y/10+np.floor(X/13)*.37)%1-.5)>.47);den=np.where(val,edge*.45,.97)*(d>3.8)*(~road);den=den*(1-.985*cutp) if o else den;s.forest(h,den,46000,3.3,kinds=(0,1,2,3,4),seed=4)
    if o:
        r=np.random.default_rng(1);[ (lambda a,b:cyl(s,a,b,float(h[int((b+46)/92*1299),int((a+70)/140*1899)]),float(h[int((b+46)/92*1299),int((a+70)/140*1899)])+.5,.35,(206,172,124)))(27+r.uniform(-10,10),13+r.uniform(-7,7)) for _ in range(60)]
    s.cam((0,0,200),(0,.01,0),40);c=s.sc.camera.data;c.type='ORTHO';c.ortho_scale=104;s.sc.camera.rotation_euler=(0,0,0);s.RK=dict(mist=(900,1000),hazemax=0,ex=.5);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP)
            if hasattr(q,'js'):json.dump(q.js,open(fn+'.json','w'))
            q.render(fn,**getattr(q,'RK',{}))
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
