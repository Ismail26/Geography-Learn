"""How satellites see: two spacecraft, the GIS town from noon to midnight, four radar targets, a 45-degree mountain and a lidar wood. python land12.py W H SPP OUT scene:value ..."""
import sys
A12=sys.argv[1:];sys.argv=['x']
import land11
from land11 import *
ARG=A12
# ---------- spacecraft, drawn on nothing ----------
def craft(v,**k):
    r_=v>.5;s=Scene(el=38,az=-140,clouds=0,sunk=1.9,**k);s.sc.render.film_transparent=True;gold=dict(rough=.28,metal=.95)
    def bx(x,y,z,a,b,c,col,rough=.6,metal=0,rx=0,ry=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(rx,ry,0));o=bpy.context.object;o.scale=(a,b,c);md=o.modifiers.new('b','BEVEL');md.width=.03;m=bpy.data.materials.new('sc');b_=nt(m).nodes['Principled BSDF'];b_.inputs['Base Color'].default_value=(*lin(col),1);b_.inputs['Roughness'].default_value=rough;b_.inputs['Metallic'].default_value=metal
        if metal>.9:
            t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=7;n.inputs['Detail'].default_value=5;bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.7;bp.inputs['Distance'].default_value=.06;co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b_.inputs['Normal'])
        o.data.materials.append(m);return o
    def wing(x0,sg,n,w):
        cyl_=bx(x0-sg*.5,0,.0,1.2,.07,.07,(180,184,190),.3,.6)
        for i in range(n):
            x=x0+sg*(i*(w+.06)+w/2);bx(x,0,0,w,.05,1.9,(200,204,208),.4,.5,rx=-.5);
            for a in range(4):
                for b in range(6):bx(x+(a-1.5)*w/4.15,-.045*math.cos(.5)-(b-2.5)*.305*math.sin(.5)*-1*0-.03,(b-2.5)*.305,w/4.5,.03,.285,(18,32,86) if (a+b)%2 else (24,42,104),.16,.35,rx=-.5).location=(x+(a-1.5)*w/4.15,(b-2.5)*.305*math.sin(.5)-.05,(b-2.5)*.305*math.cos(.5)-.02)
    if not r_:
        bx(0,0,0,1.5,1.4,1.9,(206,152,52),.28,.95);bx(0,0,1.02,1.2,1.1,.16,(214,216,220),.4,.4);cyl(s,0,-.1,-1.75,-.9,.52,(226,228,230),.35,.3);cyl(s,0,-.1,-1.78,-1.70,.42,(14,16,22),.2);cyl(s,.55,-.55,1.05,1.75,.05,(220,220,220),.4,.5);bx(-.5,-.75,.35,.5,.12,.5,(230,232,234),.4);wing(1.3,1,3,1.35);wing(-1.3,-1,3,1.35)
    else:
        bx(0,0,.35,1.7,1.2,1.2,(206,152,52),.28,.95);bx(0,-.15,-.62,7.2,.16,1.35,(228,230,232),.45,.15,rx=.6)
        for i in range(12):bx(-3.3+i*.6,-.27,-.70,.5,.05,1.12,(206,210,214),.4,.2,rx=.6)
        wing(1.4,1,2,1.3);wing(-1.4,-1,2,1.3);cyl(s,.5,-.2,.9,1.6,.05,(220,220,220),.4,.5)
    s.cam((3.4,-19.,5.6),(0,0,-.1),38);s.clear=True;return s
def snap(s,fn):
    c=s.sc;c.view_settings.exposure=-.75;im=c.render.image_settings
    try:im.media_type='IMAGE'
    except Exception:pass
    im.file_format='PNG';im.color_mode='RGBA';im.color_depth='8';c.render.filepath=fn+'.png';bpy.ops.render.render(write_still=True)
# ---------- the town through the day ----------
def tnight(v,**k):
    i=round(v*4);land11.SKY=[{},dict(el=11,az=-112,clouds=.45,sunk=1.55),dict(el=-1.5,clouds=0,sunk=.0001),dict(el=-6,clouds=0,sunk=.0001),dict(el=-8,clouds=0,sunk=.0001)][i];s=town(1.,**k)
    if i>1:
        L_=[o for o in bpy.data.objects if o.type=='LIGHT'][0];L_.data.energy=(2.6,.7,.16)[i-2];L_.data.color=(.55,.7,1.);L_.data.angle=.05;lights((.8,.7,.5)[i-2],(.6,.42,.14)[i-2])
    s.RK=dict(mist=(60,230),hazemax=(.42,.46,.2,.08,.05)[i],ex=(.36,.6,1.,1.7,1.5)[i],hz=((196,212,226),(236,190,150),(80,88,118),(24,32,52),(14,18,32))[i]);land11.SKY={};return s
def tsar(v,**k):
    land11.SKY={};land11.GS=(1500,1600);s=town(1.,**k);s.sar=True;s.tree=.36;return s
def sarpass(s,fn):
    sys.modules['land10'].thermal.__globals__;import land10;old=land10.thermal;s.tmp=s.tmp*1.;old(s,fn+'_r.png')
    from scipy.ndimage import gaussian_filter
    a=np.asarray(Image.open(fn+'_r.png').convert('L')).astype('f4')/255;g=np.random.default_rng(2);sp=gaussian_filter(g.exponential(1.,a.shape),.55);sp=sp/sp.mean();b=np.clip(a*(.45+.55*sp)*1.15,0,1)**.85;Image.fromarray((b*255).astype('u1')).save(fn+'.png')
# ---------- radar targets ----------
def target(v,**k):
    n=round(v*3);s=Scene(el=36,az=-118,clouds=.7,sunk=1.6,**k);X,Y=s.grid(-60,60,-18,190,1500,2000);q=(fbm(X*.05,Y*.05,6)-.5)*2;hl=rid(X*.018+2,Y*.018,7)*20*sm(95,170,Y)
    if n==0:h=mix(-3.,1.2,sm(52,62,Y+q*6))+hl+fbm(X*.8,Y*.8,5)*.2-.1
    elif n==1:h=np.sin(X*2.1+.3*np.sin(Y*.3))*.16*sm(46,40,Y)+(fbm(X*1.6,Y*1.6,5)-.5)*.34*sm(46,40,Y)+q*.3*sm(20,60,Y)+hl
    else:h=q*.5*sm(0,14,Y)*(n==2)+(fbm(X*.8,Y*.8,5)-.5)*.10+hl
    col=green(X,Y,(84,114,50),(118,132,64))
    if n==1:col=bl(lin((150,112,78))*(.55+.9*fbm(X*1.2,Y*1.2,6)[...,None]),col,sm(40,46,Y))
    if n==0:col=bl(col,lin((190,176,140)),sm(.6,.1,h))
    if n==3:pv=(np.abs(X)<40)&(Y<46);col=np.where(pv[...,None],lin((122,122,124))*(.8+.4*fbm(X*1.5,Y*1.5,5)[...,None]),col);col=np.where((pv&(np.abs(Y+5.2)<.10)&((X/2.4)%1<.55))[...,None],lin((232,230,220)),col);col=np.where((pv&(Y>-1.6)&(np.abs(X)<40)&(Y<40))[...,None],lin((178,174,166))*(.85+.3*fbm(X,Y,4)[...,None]),col)
    s.land(h,col,fine=4,bump=1.2 if n!=3 else .5)
    if n==0:s.water(h,-.0,deep=(16,54,74),shal=(70,112,110),k=1.,wave=.035,ws=.5,rough=.02)
    s.forest(h,sm(.42,.5,fbm(X*.06+3,Y*.06,5))*(Y>58)*(Y<150)*(h>.2),16000,6.,kinds=(0,1,2,3),seed=5);r=np.random.default_rng(4)
    if n==1:
        T=[tuft(f'st{i}',((196,164,96),(170,138,78)),7,1.,.03,.5,i) for i in range(2)];x=r.uniform(-24,24,2600);y=r.uniform(-12,40,2600);z=h[((y+18)/208*1999).astype(int),((x+60)/120*1499).astype(int)];s.scatter(T,np.stack([x,y,z],1),r.uniform(.12,.34,2600),seed=2)
    if n==2:s.forest(h,((Y>-1)&(Y<44)&(X>-7-Y*.4))*.95,5200,7.2,kinds=(0,1,2,3),seed=9)
    if n==3:
        def B(x,y,w,d,hh,c,rz=0):s.scatter([SC.bld(f'b{x}{y}',w,d,hh,c,fl=1.05)],[(x,y,0)],np.array([1.]),rot=np.array([rz]),seed=1)
        B(5.6,4.6,7.4,7.4,11.5,(206,184,160));B(16.5,7,8.4,8,7.4,(224,220,210));B(-13,24,9,8,9.,(196,206,212));B(2,28,9,8,13.,(214,204,186));B(24,26,10,8,10,(180,150,128))
        for x,y in((-6,1.6),(-10.5,1.8),(12.6,1.7),(-15,1.6)):s.scatter([s.kinds()[1]],[(x,y,0)],np.array([4.6]),seed=2)
    s.cam((0,-17,3.4),(0,8,3.5 if n!=3 else -.9),52);s.RK=dict(mist=(30,200),hazemax=.45,ex=.34);return s
# ---------- a 45-degree mountain, seen level: 10 px per unit at y=0 ----------
def peak(v,**k):
    s=Scene(el=33,az=-98,clouds=.55,sunk=1.8,**k);X,Y=s.grid(-70,70,-100,300,1700,3000);q=(fbm(X*.05,Y*.05,6)-.5)*2;d=np.maximum(np.abs(X+2),np.hypot(X+2,np.maximum(np.abs(Y)-3,0))*1.02);m=np.clip(14-d,0,99);rg=(rid(X*.20,Y*.20,8)-.42);h=m+rg*2.4*sm(0,3,m)*sm(14,11.5,m)*sm(.2,2.5,np.abs(Y))+(fbm(X*.9,Y*.9,5)-.5)*.25+rid(X*.012+3,Y*.012,7)*24*sm(150,260,Y);h=np.where(np.abs(Y)<.3,np.minimum(h,14),h);sl,_,_=s.slope(h);col=green(X,Y,(88,116,54),(122,136,70));col=bl(col,rock(X,Y,h,.5,(156,144,130),(104,96,90)),sm(.5,3.,m+q));col=bl(col,np.array([.86,.89,.94]),sm(8.6,10.6,m+q*1.4));s.land(h,col,fine=3,bump=1.3);s.forest(h,(m<1.5)*(Y>4)*sm(.5,.58,fbm(X*.05+3,Y*.05,5))*(np.abs(Y)>8)+((m>0)&(m<5)&(fbm(X*.3,Y*.3,4)>.5))*.6,90000,1.7,kinds=(2,3,1),seed=4);s.cam((0,-120,9.),(0,0,9.),2*math.degrees(math.atan(32/120)));s.RK=dict(mist=(120,360),hazemax=.42,ex=.34);return s
# ---------- lidar wood with an old fort under it ----------
CLD=((0,-44,24),(0,3,1.6),50)
def wood(v,**k):
    s=Scene(el=(40,22)[v>.5],az=(-125,-48)[v>.5],clouds=.35,sunk=1.8,**k);X,Y=s.grid(-75,75,-40,160,1700,2000);q=(fbm(X*.05,Y*.05,6)-.5)*2;h=q*1.6+1.2*np.sin(X*.07+1)+sm(20,120,Y)*9+(fbm(X*.7,Y*.7,5)-.5)*.16;R=np.hypot((X-5)/1.25,Y-3);h=h+1.5*np.exp(-((R-10)/1.)**2)*(1-np.exp(-((X-5+0*Y)/1.6)**2)*(Y<0))-1.2*np.exp(-((R-12.6)/1.1)**2)*(1-np.exp(-((X-5)/1.6)**2)*(Y<0));wl=np.abs(np.maximum(np.abs(X-6)-3.6,np.abs(Y-4)-2.5));h=h+.9*np.exp(-(wl/.55)**2);tr=np.abs(X+19-7*np.sin(Y*.09)-Y*.1);h=h-.6*np.exp(-(tr/1.1)**2)
    if v>.5:col=lin((170,150,122))*(.80+.35*fbm(X*.6,Y*.6,6))[...,None]
    else:col=green(X,Y,(74,100,44),(96,116,54))
    s.land(h,col,fine=3,bump=.9)
    if v<.5:
        s.forest(h,.95*(Y>-26)*(Y<130)*(tr>1.4)+0*X,8200,6.4,kinds=(0,1,0,2,3),seed=6);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();r=np.random.default_rng(3);P=[];from mathutils import Vector
        for i in range(4300):
            x,y=r.uniform(-34,34),r.uniform(-22,34);z=40.;fst=None;n=0;g=float(h[int((y+40)/200*1999),int((x+75)/150*1699)])
            while z>g+.35 and n<7:
                ok,p,_,_,o,_=s.sc.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)))
                if not ok:break
                if p.z<g+.35:break
                if r.random()<.45:
                    if len([1 for _ in ()])==0 and fst is None:fst=p.z
                    P.append((x,y,p.z,0 if n==0 else 1));n+=1
                    if r.random()<.42:z=None;break
                z=p.z-.12
            if z is not None:P.append((x,y,g+.05,2))
        o_=[[round(float(a),2) for a in p[:3]]+[p[3]] for p in P];s.js=dict(p=o_);print('points',len(P),sum(p[3]==2 for p in P),flush=True)
    s.cam(*CLD);s.RK=dict(mist=(50,220),hazemax=.38,ex=.34);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP)
            if hasattr(q,'js'):json.dump(q.js,open(fn+'.json','w'))
            sarpass(q,fn) if hasattr(q,'sar') else snap(q,fn) if hasattr(q,'clear') else q.render(fn,**getattr(q,'RK',{}));print('ok',a,flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
