"""Water topics: river basin (terrain from dem.py), groundwater cutaway, tidal harbour. python land6.py W H SPP OUT scene:value ..."""
import sys
A6=sys.argv[1:];sys.argv=['x']
from land4 import *
import scenes as SC,json
from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf
ARG=A6
def cyl(s,x,y,z0,z1,r,col,rough=.6,metal=0,name='c'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=z1-z0,location=(x,y,(z0+z1)/2),vertices=20);o=bpy.context.object;m=bpy.data.materials.new(name);b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(col),1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def box3(s,x,y,z,a,b_,c,col,rough=.8,rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,0,rz));o=bpy.context.object;o.scale=(a,b_,c);m=bpy.data.materials.new('b');b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(col),1);b.inputs['Roughness'].default_value=rough;o.data.materials.append(m);return o
# ---------- river basin ----------
BC=((0,-44,43),(0,36,1.5),50);ZS=.46
def bload():
    d=np.load('/home/claude/hd/basin.npz');h=d['h'];ny,nx=h.shape;to=d['to'];A=d['A'];n=h.size
    ox=d['ox'];main=[int(np.argmax(np.where(ox,A,0)))];up={}
    big=np.where(A>60)[0]
    for k in big:
        if to[k]>=0 and not ox[k]:up.setdefault(int(to[k]),[]).append(int(k))
    while main[-1] in up:main.append(max(up[main[-1]],key=lambda q:A[q]))
    return h,to,A,d['o'],ox,main,up
def rivers():
    """smoothed channel lines: list of (points, areas)"""
    h,to,A,o,ox,main,up=bload();ny,nx=h.shape;xy=lambda k:(k%nx/(nx-1)*110-55,k//nx/(ny-1)*100);T=170;R=[]
    heads=[k for k in np.where(A>T)[0] if not ox[k] and not any(A[q]>T for q in up.get(int(k),[]))];done=set()
    for k in sorted(heads,key=lambda k:h.ravel()[k],reverse=True):
        P=[];S=[]
        while True:
            P.append(xy(k));S.append(A[k])
            if k in done or to[k]<0 or ox[k]:break
            done.add(k);k=int(to[k])
        if len(P)<4:continue
        P=np.array(P,float);q=np.pad(P,((6,6),(0,0)),mode='edge');w=np.exp(-np.linspace(-2,2,13)**2);w/=w.sum();Q=np.stack([np.convolve(q[:,i],w,'valid') for i in(0,1)],1);Q[0]=P[0];Q[-1]=P[-1];R.append((Q,np.array(S)))
    return R
def basin(v,**k):
    s=Scene(el=52,az=-60,clouds=0,sunk=1.7,**k);h0,to,A,o,ox,main,up=bload();ny,nx=h0.shape;X,Y=s.grid(-55,55,0,100,1500,1360);h=mc(gf(h0,.95),[Y/100*(ny-1),(X+55)/110*(nx-1)],order=1)*ZS;n=A.size
    P=np.concatenate([q for q,_ in rivers()]);S=np.concatenate([a for _,a in rivers()]);d,ix=cKDTree(P).query(np.stack([X.ravel(),Y.ravel()],1));d=d.reshape(X.shape);a=S[ix].reshape(X.shape)/n;w=.17+1.25*a**.5
    zr=mc(gf(h0,.6),[P[:,1]/100*(ny-1),(P[:,0]+55)/110*(nx-1)],order=1)*ZS;zc=gf(zr[ix].reshape(X.shape),2.)
    cst=6+0*X;sea=mc((h0<=0).astype(float),[Y/100*(ny-1),(X+55)/110*(nx-1)],order=1);land=1-sm(.3,.7,sea+(fbm(X*.5,Y*.5,5)-.5)*.5)
    h=h+fbm(X*.7,Y*.7,5)*.22+rid(X*.25,Y*.25,6)*.35*sm(2,6,h);h=np.where(d<w*5,np.minimum(h,zc+.06+np.clip(d-w,0,9)*.42),h);h=mix(h,np.minimum(h,zc)-.32,np.exp(-(d/w)**4));h=mix(-1.6+.9*sm(.9,.35,sea),h+.28,land)
    sl,_,_=s.slope(h);z=h+(fbm(X*.2,Y*.2,5)-.5)*2;col=green(X,Y,(84,108,50),(122,130,66),.05);low=sm(2.6,1.,h)*sm(.5,.25,sl);u=(np.floor(X/3.1+np.floor(Y/2.6)*.41)*7+np.floor(Y/2.6)*3)%5;F=np.stack([lin(c) for c in((126,146,70),(194,176,104),(104,130,60),(150,134,84),(150,162,92))])[u.astype(int)%5]*(.75+.5*fbm(X*.9,Y*.9,5)[...,None]);col=bl(col,F,low*sm(.42,.5,fbm(X*.06+9,Y*.06,4))*land)
    col=bl(col,rock(X,Y,h,.6),np.maximum(sm(1.0,1.6,sl),sm(6.3,7.6,z)));col=bl(col,np.array([.82,.86,.92]),sm(6.9,8.1,z)*sm(2.4,1.4,sl));col=bl(col,lin((216,198,152)),sm(.6,.2,h)*sm(.02,.25,sea)*land);s.land(h,col,fine=2.6,bump=1.1)
    s.water(np.where((d<w*1.6)&(land>.5),h,60),zc+.22,k=5.,wave=.12,ws=2.,deep=(20,104,168),shal=(70,160,200),rough=.16);s.water(np.where(land<.98,h,60),-.02,deep=(12,66,98),shal=(84,162,160),k=1.1,wave=.35,ws=1.)
    den=sm(1.5,.9,sl)*sm(.40,.54,fbm(X*.10+3,Y*.10+8,5))*(h>.7)*(z<6.1)*(d>w*1.9)*(1-low*.75);s.forest(h,den,150000,.62,kinds=(0,1,2,3),seed=4);s.cam(*BC);s.RK=dict(mist=(60,220),hazemax=.24,ex=.62);s.bas=True;return s
def poswrite(s,fn):
    """world position seen by each pixel"""
    import OpenEXR
    sc=s.sc;sc.cycles.samples=1;sc.cycles.use_denoising=False;sc.view_layers[0].use_pass_position=True;im=sc.render.image_settings
    for o in list(bpy.data.objects):
        if o.name.startswith('p') or o.name.startswith('src'):o.hide_render=True
    try:im.media_type='MULTI_LAYER_IMAGE'
    except Exception:pass
    im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';sc.render.filepath=fn+'.exr';bpy.ops.render.render(write_still=True)
    with OpenEXR.File(fn+'.exr',separate_channels=True) as f:
        ch={n:np.array(c.pixels) for p in f.parts for n,c in p.channels.items()};K=[k for k in ch if 'Position' in k];print(K);np.savez(fn+'_pos.npz',**{k[-1]:ch[k] for k in K})
    os.remove(fn+'.exr')
# ---------- groundwater ----------
def wt(x,v):return -1.7-.9*np.exp(-((x+16.6)/7.)**2)-v*(.7+5.6*np.exp(-np.abs(x-.5)*.13))
def aquifer(v,**k):
    s=Scene(el=46,az=-150,clouds=.35,sunk=1.75,**k);X,Y=s.grid(-80,80,0,130,1500,1100);n=fbm(X*.10,Y*.10,6)-.5;cx=lambda y:-16.6+2.2*np.sin(y*.12)+y*-.06;ds=np.abs(X-cx(Y));f=lambda x,y,ds:.12+(fbm(x*.07,y*.07,5)-.5)*.5
    h=f(X,Y,ds)+fbm(X*.9,Y*.9,5)*.10+rid(X*.02+1,Y*.02,7)*9*sm(70,120,Y);h=h-3.3*np.exp(-(ds/2.3)**2.6);sl,_,_=s.slope(h);dry=v;gA=tuple(mix(np.array((82,112,50)),np.array((158,140,88)),dry*.8));gB=tuple(mix(np.array((116,134,66)),np.array((180,156,100)),dry*.8));col=green(X,Y,gA,gB)
    pv=np.hypot(X-9,Y-31);c=lin((74,128,44))*(.7+.6*fbm(X,Y,5)[...,None])*(1+.10*np.sin(pv*5.5))[...,None];col=bl(col,c,sm(12.4,12.1,pv));pv2=np.hypot(X-36,Y-40);col=bl(col,lin((186,166,96))*(.8+.4*fbm(X,Y,5)[...,None]),sm(12.4,12.1,pv2));col=bl(col,lin((132,112,84)),sm(-1.2,-2.2,h));col=bl(col,rock(X,Y,h),sm(.9,1.5,sl)*(Y>60));s.land(h,col,fine=3,bump=1.1)
    lv=-2.35 if wt(np.array(-16.6),v)>-3.40 else None
    if lv is not None:lv=lv-.5*v;s.water(np.where(ds<4,h,60),lv,deep=(24,84,104),shal=(88,150,150),k=1.6,wave=.3,ws=1.5)
    rip=np.exp(-((ds-4.6)/2.2)**2);den=(rip*.8+sm(.56,.66,fbm(X*.07+3,Y*.07+8,5))*.5)*(ds>3.4)*(pv>13)*(pv2>13)*(np.hypot(X-14,Y-6)>5)*(np.hypot(X-.5,Y-3)>4)*(Y>1.2)*(Y<118);seasonal(s,1-.72*max(0,v-.35)/.65,.0,0,0)
    if v>.35:
        for me in s.kinds()[:2]:
            for m in me.materials:
                for nd in m.node_tree.nodes:
                    if nd.type=='HUE_SAT':nd.inputs['Saturation'].default_value=mix(.82,.42,(v-.35)/.65)
    s.forest(h,den,30000,2.5,kinds=(0,1),seed=4)
    top=lambda x:f(x,0*x,0)-3.3*np.exp(-(np.abs(x+16.6)/2.3)**2.6)
    def strat(x,z,n):
        g=top(x);dep=g-z;q=vn(x*3.1+9,z*3.4)*.5+vn(x*6.7,z*7.1)*.5;peb=vn(x*9.,z*10.);sand=lin((214,178,122))*(.62+.55*q)[...,None];lay=sm(.42,.6,fbm(x*.10,z*.9+3,4));sand=bl(sand,lin((186,146,98))*(.6+.6*peb)[...,None],lay*.7);sand=bl(sand,lin((120,112,104))*(.6+.8*peb)[...,None],sm(.66,.74,vn(x*4.3+5,z*4.9))*.7)
        soil=lin((92,64,42))*(.6+.8*q)[...,None];c=bl(sand,soil,sm(1.15,.75,dep+n*.5));w=sm(.10,-.14,z-wt(x,v)-n*.10)*(1-sm(1.0,.8,dep));wet=c*np.array([.16,.42,.62])*1.05+lin((22,92,150))*.55*(.7+.6*q)[...,None];c=bl(c,wet,w);cap=sm(.10,.0,np.abs(z-wt(x,v)-.25-n*.2)-.22)*(1-w)*.35;c=c*(1-cap[...,None]*.5)
        cl=sm(-10.2,-10.5,z+n*1.1+.25*np.sin(x*.2));clay=lin((108,104,112))*(.65+.5*fbm(x*.5,z*3.,5))[...,None];c=bl(c,clay,cl)
        if lv is not None:c=np.where(((z>top(x))|(np.abs(z-lv)<0))[...,None],lin((40,112,134)),c)
        return c*1.25
    tp=(lambda x:np.maximum(top(x),lv*1. if lv is not None else -99));st0=strat
    def strat2(x,z,n):
        c=st0(x,z,n)
        if lv is not None:c=np.where((z>top(x)-.02)[...,None]&(np.abs(x+16.6)<3.4)[...,None],lin((44,122,146))*(.8+.4*fbm(x*.8,z*2,4))[...,None],c)
        return c
    SC.wall(s,-46,46,tp,-21.,strat2,bump=.9,dim=.66)
    cyl(s,.5,-.35,-9.4,.9,.20,(196,202,206),.35,.6);[cyl(s,.5,-.36,-9.2+i*.28,-9.12+i*.28,.225,(40,44,48)) for i in range(8)];box3(s,.5,2.2,1.0,2.4,2.0,1.9,(196,120,84));box3(s,.5,2.2,2.05,2.8,2.4,.22,(92,96,100));cyl(s,3.4,2.6,.1,2.7,.85,(206,212,216),.4,.5);cyl(s,.5,-.1,.7,1.0,.34,(60,90,130),.4,.4)
    cyl(s,13,-.35,-2.75,1.0,.24,(140,128,112),.8);box3(s,13,-.1,1.05,1.1,1.1,.16,(120,96,70));[cyl(s,13+a,.2,.1,2.3,.07,(110,86,62)) for a in(-.7,.7)];box3(s,13,.2,2.4,2.2,1.6,.16,(150,74,52))
    hs=SC.houses();G=lambda a,b:h[int(b/130*1099),int((a+80)/160*1499)];s.scatter(hs,[(16.5,6.5,G(16.5,6.5))],np.array([2.3]),rot=np.array([.3]),seed=1);s.scatter(hs,[(-25,16,G(-25,16)),(24,58,G(24,58)),(-6,62,G(-6,62))],np.full(3,2.2),seed=6)
    a0=.9;[cyl(s,9+math.cos(a0)*r,31+math.sin(a0)*r,.2,1.5,.07,(210,214,218)) for r in(3,6,9,11.6)];o=box3(s,9+math.cos(a0)*5.8,31+math.sin(a0)*5.8,1.6,11.8,.12,.14,(214,218,222),rz=a0)
    s.cam((0,-60,16.5),(0,0,-1.3),47);s.RK=dict(mist=(80,240),hazemax=.40,ex=.45);return s
# ---------- tidal harbour ----------
def boat(name,hull,L=3.4,B=1.25,cab=True):
    V=[];F=[];M=[];N=11
    for i in range(N):
        t=i/(N-1);w=B/2*(1-(2*t-1.0)**4*.0)*min(1,(1-t)*2.6)**.6*(.86 if i==0 else 1);sh=.62+.28*t*t;V+=[((t-.5)*L,-w,sh),((t-.5)*L,-w*.72,.16),((t-.5)*L,0,.0+.10*t*t),((t-.5)*L,w*.72,.16),((t-.5)*L,w,sh),((t-.5)*L,0,sh-.14)]
    for i in range(N-1):
        a=i*6;b=a+6
        for j in range(4):F.append((a+j,b+j,b+j+1,a+j+1));M.append(0 if j in(0,3) else 1)
        F+=[(a,a+5,b+5,b),(a+5,a+4,b+4,b+5)];M+=[2,2]
    F.append((0,1,2,3,4,5));M.append(0)
    def bx(x0,x1,y0,y1,z0,z1,m):
        i=len(V);V.extend([(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]);F.extend([(i,i+1,i+5,i+4),(i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7),(i+4,i+5,i+6,i+7)]);M.extend([m]*5)
    if cab:bx(-.55,.45,-.38,.38,.5,1.25,3);bx(-.45,.46,-.385,.385,.86,1.12,4);bx(-.65,.55,-.45,.45,1.25,1.32,0);bx(-.10,-.05,-.025,.025,1.3,2.5,2)
    else:bx(.18,.24,-.03,.03,.5,4.2,2);bx(-1.3,.2,-.03,.03,1.1,1.16,2);bx(-.3,.8,-.33,.33,.5,.82,3)
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F)
    for c,r in((hull,.35),((150,48,40),.6),((186,150,104),.7),((238,238,232),.45),((28,40,50),.1)):
        m=bpy.data.materials.new(name);b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=r;me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(M,'i4'));me.update();return me
def tide(v,**k):
    lv=-2.9+4.1*v;s=Scene(el=36,az=-128,clouds=.30,sunk=1.75,**k);X,Y=s.grid(-80,80,-24,170,1400,1500);n=fbm(X*.08,Y*.08,6)-.5;sh=Y-33+5*np.sin(X*.06+.6)+n*9+.012*(X-2)**2*-.35
    h=np.where(sh<0,np.maximum(-3.1,.9+sh*.105),.9+sh*.10)+fbm(X*.6,Y*.6,5)*.16+n*1.0*sm(-30,-6,sh);c=np.abs(X-3-5*np.sin(Y*.085));h=mix(h,np.minimum(h,-3.35),np.exp(-(c/2.4)**2.4)*sm(30,18,Y));c2=np.minimum(np.abs(X+12-6*np.sin(Y*.13+1)-Y*.25),np.abs(X-22+5*np.sin(Y*.11)+Y*.3));h=h-1.0*np.exp(-(c2/1.1)**2)*sm(27,20,Y)*(h<.2);h=h+sm(4,60,sh)*(fbm(X*.03,Y*.03,5)*16+rid(X*.02,Y*.02,7)*8*sm(30,90,sh))
    sl,_,_=s.slope(h);col=green(X,Y,(84,112,50),(124,134,66));mud=lin((132,112,88))*(.62+.6*fbm(X*.5,Y*.5,6)[...,None]);weed=lin((70,82,40))*(.6+.7*fbm(X*2,Y*2,4)[...,None]);sand=lin((214,192,146))*(.8+.35*fbm(X*2,Y*2,4)[...,None]);t=h+n*.6
    lo=bl(mud,weed,sm(.52,.62,fbm(X*.22+4,Y*.22,5))*sm(-2.6,-1.,t)*.7);col=bl(col,sand,sm(2.4,1.9,t));col=bl(col,lo,sm(1.0,.4,t));col=bl(col,rock(X,Y,h),sm(.9,1.5,sl)*(h>1));wet=sm(lv+1.6,lv+.1,h)*sm(1.4,.9,h);col=col*(1-.40*wet[...,None]);s.land(h,col,rough=.93-.62*wet*sm(.35,.15,sl),fine=2.6,bump=1.)
    fo=np.exp(-((lv-h-.05)/.06)**2)*(.2+fbm(X*1.4,Y*1.4,5))*.55;s.water(h,lv,deep=(16,72,92),shal=(98,140,128),k=.75,wave=.38,ws=.9,foam=np.clip(fo,0,1),rough=.07)
    G=lambda a,b:float(h[int((b+24)/194*1499),int((a+80)/160*1399)])
    # pier on posts, weed below the high-water mark
    for i in range(12):
        y=3+i*3.2
        for a in(10.2,12.4):
            z0=G(a,y)-1;cyl(s,a,y,z0,.75,.19,(48,56,36),.9);cyl(s,a,y,.75,2.3,.18,(150,126,96),.85)
    box3(s,11.3,21,2.32,2.9,38,.20,(168,144,112),.85);[box3(s,a,21,3.0,.06,38,.07,(156,132,102)) for a in(9.95,12.65)];[cyl(s,a,3+i*3.2,2.3,3.05,.06,(150,126,96)) for i in range(12) for a in(9.95,12.65)];box3(s,11.3,6,3.1,1.5,1.7,1.5,(196,60,44));box3(s,11.3,6,3.95,1.8,2.0,.16,(70,74,80))
    H_=[boat('a',(36,84,140)),boat('b',(236,234,224),cab=False),boat('c',(178,44,38)),boat('d',(44,120,96),cab=False)];r=np.random.default_rng(5)
    for i,(a,b,rz,sc) in enumerate(((-6.4,3.,.5,1.35),(5.2,8.,1.2,1.3),(-1.5,13,2.6,1.25),(-14,12,.2,1.2),(7.2,19,1.6,1.2),(-8.5,21,2.9,1.2),(18,12,.9,1.3),(24,20,2.2,1.2),(1.5,25,1.9,1.1))):
        g=G(a,b);fl=lv-.28*sc>g;o=bpy.data.objects.new('boat',H_[i%4]);o.scale=(sc,)*3;o.location=(a,b,(lv-.28*sc) if fl else g-.03);o.rotation_euler=(0 if fl else (.30 if i%2 else -.26),0,rz);s.sc.collection.objects.link(o)
        cyl(s,a+1.6*math.cos(rz)*sc*1.3,b+1.6*math.sin(rz)*sc*1.3,lv-.1 if lv>g+.1 else g,lv+.22 if lv>g+.1 else g+.35,.20,(226,120,40))
    P=[]
    for i in range(700):
        a,b=r.uniform(-60,60),r.uniform(30,74);g=G(a,b);q=float(sh[int((b+24)/194*1499),int((a+80)/160*1399)])
        if 5<q<30 and all((a-p[0])**2+(b-p[1])**2>10 for p in P):P.append((a,b,g))
    s.scatter(SC.houses(),P,np.full(len(P),1.45),seed=2);dd=cKDTree(np.array(P)[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);s.forest(h,sm(.44,.58,fbm(X*.07+3,Y*.07+8,5))*(sh>7)*(dd>2.4)*(np.abs(X-11.3)>3),60000,2.0,kinds=(0,1,2),seed=4)
    s.cam((-1,-23,9.2),(1.5,20,1.6),50);s.RK=dict(mist=(50,230),hazemax=.40,ex=.45);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(fn,**getattr(q,'RK',{}))
            if getattr(q,'bas',0):poswrite(q,fn)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
