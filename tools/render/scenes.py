from bl import *
def volcano(v,**k):
    s=Scene(el=30,az=-125,**k);X,Y=s.grid(-46,46,-14,78,1100,1100);cx,cy=2,30
    dx,dy=X-cx,Y-cy;w=fbm(X*.12,Y*.12,4)-.5;d=np.hypot(dx,dy)*(1+.12*w);a=np.arctan2(dy,dx)
    R=mix(40,19,v);H0=mix(6.5,13.5,v);cone=H0*np.clip(1-d/R,0,1)**mix(1.25,1.75,v)
    gul=rid(a*mix(3,5.5,v)+9,d*.10+3,5)*sm(1.2,7,d)*sm(R,R*.3,d)*mix(.35,1.5,v)
    h=cone-gul+fbm(X*.07,Y*.07,6)*2.2*sm(R*.5,R*1.1,d)+rid(X*.03+4,Y*.03+1,7)*9*sm(30,60,np.hypot(dx*.8,dy-6))*sm(24,50,Y)+fbm(X*1.1,Y*1.1,5)*.18
    cr=1.5;h=h-mix(1.0,1.6,v)*np.exp(-(np.hypot(dx,dy)/cr)**4)
    # lava streams
    lv=np.full(X.shape,9.)
    for q,(a0,ln) in enumerate(((-1.75,1.),(-1.25,.72),(-2.5,.8))):
        L=mix(30,9,v)*ln;t=np.hypot(dx,dy);path=a0+(.16*np.sin(t*.28+q*2)+.06*np.sin(t*.9+q))*np.minimum(1,t/6);da=(a-path+np.pi)%(2*np.pi)-np.pi;wd=np.abs(da)*t/(mix(.40,.26,v)*(1+t*.035))+np.clip((t-L)/1.2,0,9)*1.4+(t<cr*.7)*9;lv=np.minimum(lv,wd)
    lm=sm(1.25,.75,lv+ (fbm(X*1.6,Y*1.6,4)-.5)*.7);h=h-.10*lm+.10*np.exp(-((lv-1.35)/.25)**2)
    sl,_,_=s.slope(h);z=h
    n=fbm(X*.5,Y*.5,6);col=np.empty(X.shape+(3,));g=lin((74,86,44))*(.7+.8*n[...,None]);g2=lin((112,104,62));g=g*(1-sm(.45,.65,fbm(X*.15+7,Y*.15,5))[...,None])+g2*sm(.45,.65,fbm(X*.15+7,Y*.15,5))[...,None]
    rk=lin((78,68,62))*(.6+.8*n[...,None]);ash=lin((52,46,44))*(.7+.6*n[...,None]);up=sm(mix(3.2,3.6,v),mix(5,6.2,v),z+n*2-1)*sm(R*1.05,R*.6,d);m=np.clip(up+sm(.75,1.2,sl)*.9,0,1)[...,None];col=g*(1-m)+(rk*.4+ash*.6)*m
    sn=(sm(8.4,10.2,z+n*2.4-1.2)*sm(1.35,.8,sl)*v)[...,None]*(1-sm(2.4,1.7,np.hypot(dx,dy))[...,None]);sn=np.maximum(sn,(sm(7.5,9.5,z+n*2-1)*sm(1.6,.9,sl)*sm(30,45,np.hypot(dx,dy)))[...,None]);col=col*(1-sn)+.82*sn
    col=col*(1-lm[...,None])+.02*lm[...,None]
    crk=rid(X*1.3+2,Y*1.3,5);hot=lm*sm(.42,.75,crk+.35*sm(1,.1,lv)+.25*np.exp(-np.hypot(dx,dy)/8));cl=np.maximum(hot,sm(cr*.8,cr*.3,np.hypot(dx,dy)));em=cl[...,None]*np.array([1.,.115,.008])*mix(3.4,4.2,v)*(.4+cl[...,None])
    s.land(h,col,rough=.93-.0*lm,emis=em,fine=3.2,bump=1.4)
    dn=sm(.6,.35,sl)*sm(.40,.58,fbm(X*.1+3,Y*.1+8,5))*(1-m[...,0])*(lv>2)*sm(9,14,d)*(h<5);s.forest(h,dn*.9,26000,.62+.0*h,kinds=(2,3,0),seed=4)
    s.cam((-3,-15,6.2),(1.6,30,6.6),46)
    return s
from scipy.spatial import cKDTree
def near(P,X,Y):
    P=np.asarray(P,float);Q=np.concatenate([np.linspace(P[i],P[i+1],24,endpoint=False) for i in range(len(P)-1)]);d,i=cKDTree(Q).query(np.stack([X.ravel(),Y.ravel()],1),workers=2);return d.reshape(X.shape),i.reshape(X.shape)/len(Q),Q
GR=(84,98,48);GR2=(128,120,66);RK=(118,108,98);RK2=(84,78,74);SA=(206,184,138)
def green(X,Y,a=GR,b=GR2,s=.12,seed=0):
    n=fbm(X*.7+seed,Y*.7,6)[...,None];m=sm(.42,.66,fbm(X*s+7+seed,Y*s,5))[...,None];return (lin(a)*(1-m)+lin(b)*m)*(.55+.9*n)
def rock(X,Y,h,strat=0,a=RK,b=RK2):
    n=fbm(X*.9,Y*.9,6);q=n if not strat else .5*n+.5*fbm(h*strat+n*1.2,X*.05,4);q=sm(.25,.7,q)[...,None];return lin(b)*(1-q)+lin(a)*q
def bl(a,b,m):m=np.clip(m,0,1)[...,None];return a*(1-m)+b*m
def valley(v,**k):
    s=Scene(el=46,az=-150,**k);X,Y=s.grid(-40,40,-12,90,1000,1100);dp=mix(1.,8,sm(0,.5,v));fl=sm(.42,1,v)*9;rx=lambda y:mix(.8,3.6,v)*np.sin(y*mix(.16,.21,v)+.6)+mix(.3,1.2,v)*np.sin(y*.37)
    d=np.abs(X-rx(Y));e=np.abs(X+1.5*np.sin(Y*.05));sw=mix(3,16,v);wob=(fbm(X*.13,Y*.13,5)-.5)*mix(1,5,v);wall=np.clip((np.minimum(e,d+fl*.6)+wob-fl)/sw,0,1);T=dp
    h=T*wall**.8+fbm(X*.06,Y*.06,6)*3*wall+(rid(X*.09,Y*.09,7)-.3)*mix(.8,5,v)*wall*(1-wall*.4)+rid(X*.025+3,Y*.025,7)*16*sm(40,85,Y)*sm(2,20,np.abs(X));bd=.55+mix(0,.45,v);h=h+fbm(X*1.2,Y*1.2,5)*.16;h=np.where(d<bd*2.2,mix(-.45,h,sm(bd*.6,bd*2.2,d)),h)
    h=erode(h,s.cell,12);sl,_,_=s.slope(h);col=green(X,Y);col=bl(col,rock(X,Y,h,1.1),sm(.95,1.5,sl+(fbm(X*.6,Y*.6,5)-.5)*.9));col=bl(col,lin(SA)*(.7+.5*fbm(X*2,Y*2,4)[...,None]),sm(.25,-.1,h)*sm(bd*2.6,bd*1.2,d));s.land(h,col,fine=3.4,bump=1.5);s.water(h,-.08,k=1.6,wave=.45,ws=1.6)
    den=sm(1.5,.9,sl)*sm(.34,.54,fbm(X*.11+3,Y*.11+8,5))*(h>.3)*(d>bd*2.3);s.forest(h,den,42000,mix(.9,1.0,v),kinds=(0,1,2,3),seed=4);s.cam((rx(-9.)+.8,-11.5,mix(4.6,8.4,sm(0,1,v))+T*.25),(rx(14.)*.4,26,1.2+T*.18),50);return s
def meander(v,**k):
    s=Scene(el=40,az=-60,**k);X,Y=s.grid(-56,56,-26,86,1150,1150);t=min(1,v/.72);am=mix(2,10,sm(0,1,t));pin=sm(.2,.74,v)*.95;cut=v>.78;P=[]
    for i in range(121):
        u=i/120;q=(u-.5)*2*math.pi*2.3;P.append(((u-.5)*130-math.sin(2*q)*pin*8.0,14-am*math.sin(q)*(1 if abs(q)<6.5 else .8)))
    from scipy.interpolate import splprep,splev
    sp_=lambda q,n:np.stack(splev(np.linspace(0,1,n),splprep(np.array(q).T,s=0,k=3)[0]),1)
    P=sp_(P[::3],400);O=None;Q=P
    if cut:
        best=(9e9,0,0)
        for a in range(120,230,2):
            for b in range(a+45,a+110,2):
                dd=np.hypot(*(P[a]-P[b]))
                if dd<best[0] and abs((P[a,0]+P[b,0])/2-4)<16:best=(dd,a,b)
        a,b=best[1:];O=P[a+9:b-8];Q=sp_(np.concatenate([P[:a-9:8],P[b+9::8]]),400);print('neck',best,P[a],P[b])
    d,_,_=near(Q,X,Y);do=near(O,X,Y)[0] if O is not None else np.full(X.shape,99.);w=1.75
    A=np.array(P);tr=cKDTree(A);_,ix=tr.query(np.stack([X.ravel(),Y.ravel()],1));ix=np.clip(ix,12,len(P)-13);mid=(A[ix-12]+A[ix+12])/2-A[ix];l=np.hypot(mid[:,0],mid[:,1])+1e-6;ins=(((X.ravel()-A[ix,0])*mid[:,0]+(Y.ravel()-A[ix,1])*mid[:,1])/l).reshape(X.shape)*1.;Lc=l.reshape(X.shape);from scipy.ndimage import gaussian_filter as gf;Lc=gf(Lc,14)
    n=fbm(X*.35,Y*.35,5)-.5;bar=sm(w*2.6,w*1.4,d+n*2)*sm(.2,1.1,ins)*sm(.16,.75,Lc)*(0 if cut else 1);h=.55+fbm(X*.05,Y*.05,5)*1.2+fbm(X*.9,Y*.9,5)*.16;h=h*.55+.12;h=mix(h,-.9,np.exp(-(d/w)**3));h=mix(h,-.6,np.exp(-(do/(w*.85))**3));h=np.where(bar>0,np.minimum(h,mix(h,.12+.10*(d-w),bar)),h);h=h+rid(X*.02,Y*.02,7)*14*sm(52,84,Y)
    col=green(X,Y,(86,104,46),(120,124,62),.09);col=bl(col,lin((214,196,152))*(.75+.4*fbm(X*1.7,Y*1.7,4)[...,None]),bar);col=bl(col,lin((120,100,70)),sm(w*1.3,w*1.0,d)*(bar<.2)*.7)
    s.land(h,col,fine=3,bump=1.2);s.water(h,.02,deep=(34,58,50),shal=(120,122,88),k=1.8,wave=.25,ws=1.2,rough=.05);den=sm(.40,.55,fbm(X*.10+3,Y*.10+8,5)+.12*sm(w*4,w*2,d))*(d>w*1.7)*(do>w*1.5)*(bar<.05);s.forest(h,den*.95,52000,1.25,kinds=(0,1,0,1),seed=5);s.cam((2,-34,33),(2,15,-2),46);return s
def delta(v,**k):
    s=Scene(el=38,az=-65,**k);X,Y=s.grid(-60,60,-34,76,1150,1100);R=2+v*32;yc=30;r=np.hypot(X,(Y-yc));a=np.arctan2(X,yc-Y);ch=max(1,round(v*8));ed=R*(1+.13*np.sin(a*7)+(fbm(X*.12,Y*.12,6)-.5)*.9);fan=sm(1.6,-1.2,r-ed)*(Y<yc+3);up=sm(-1.5,1.5,Y-yc+(fbm(X*.12,Y*.12,6)-.5)*7);S=[]
    for i in range(ch):
        q=0 if ch==1 else mix(-1.1,1.1,i/(ch-1));S.append([(math.sin(q*min(1,u/5))*R*u/10*1.1+math.sin(u*1.3+i*2)*.9*min(1,u/3)*min(1,v*2),yc-math.cos(q*min(1,u/5))*R*u/10*1.1) for u in range(11)])
    dm=np.full(X.shape,99.)
    for p in S:dm=np.minimum(dm,near(p,X,Y)[0]*(1.25 if ch>2 else .9))
    dr=near([(0,yc)]+[(1.8*math.sin(u*.7),yc+u*6) for u in range(1,10)],X,Y)[0];ld=np.maximum(fan,up);h=mix(-2.6,.16+fbm(X*.09,Y*.09,5)*.34,ld**.6)+fbm(X*.8,Y*.8,5)*.14-.05;h=h+up*(fbm(X*.04,Y*.04,6)*2.4*sm(yc+4,yc+22,Y)+rid(X*.022+2,Y*.022,7)*13*sm(yc+22,yc+46,Y));h=mix(h,-.5,np.exp(-(dm/.85)**2.4)*(fan>.3));h=mix(h,-.8,np.exp(-(dr/1.6)**2.6))
    col=bl(green(X,Y,(74,100,42),(104,122,58)),lin((150,128,88)),sm(.22,.05,h));sl,_,_=s.slope(h);col=bl(col,rock(X,Y,h),sm(.9,1.4,sl));s.land(h,col,fine=3,bump=1.1)
    plume=np.exp(-np.clip(r-R,0,99)/mix(4,9,v))*(.55+.8*fbm(X*.10+2,Y*.10,6))*sm(1.75,.9,np.abs(a));plume=np.maximum(plume,np.exp(-(np.minimum(dm,dr)/1.5)**2)*(ld>.3));dc=np.clip(plume,0,1)[...,None]*.85;f=sm(0,1.8,.02-h)[...,None];wc=(lin((70,128,122))*(1-f)+lin((12,52,72))*f)*(1-dc)+lin((150,126,84))*dc
    s.water(h,.02,k=1.7,wave=.35,ws=1.0,col=wc,rough=.08);den=sm(.44,.58,fbm(X*.13+3,Y*.13+8,5))*(h>.17)*(dm>1.4)*(dr>2.4)*(sl<.8);s.forest(h,den*.9,40000,1.0,kinds=(0,1,0,1),seed=6);s.cam((-6,-44,30),(0,12,-3),44);return s
def glacier(v,**k):
    s=Scene(el=44,az=-158,**k);X,Y=s.grid(-46,46,-14,100,1050,1200);c=2.6*np.sin(Y*.045+.4);x=np.abs(X-c);n=fbm(X*.12,Y*.12,6)-.5
    b=17*np.clip((x+n*3.5)/19,0,1.6)**2.5+rid(X*.06+2,Y*.06,8)*13*sm(8,24,x)-.6+fbm(X*.5,Y*.5,5)*.5+Y*.02+rid(X*.03,Y*.03+3,8)*26*sm(58,96,Y)*sm(0,1,1);b=erode(b,s.cell,16,tal=1.1)
    ym=16;mor=1.7*np.exp(-((Y-ym-1.2*np.sin(X*.3)-(x*x)*.02)/1.1)**2)*sm(12,7,x)*(v>.34)*(.7+.8*fbm(X*.7,Y*.7,5));b=b+mor;b=np.where((v>.34)&(Y>ym),b-1.5*sm(ym,ym+3,Y)*sm(11,5,x),b);front=mix(-20,74,v);zz=Y-front+(fbm(X*.25,Y*.25,5)-.5)*3
    cre=rid(X*.10+.5,Y*.42+np.abs(X-c)**2*.012,6);ice=np.where(zz>0,3.6*np.clip(zz/20,0,1)**.55-.0075*x*x+.05*np.clip(Y-front,0,90)-.1+.55*(cre-.5)*sm(0,3,zz),-99);on=ice>b;h=np.maximum(b,ice);sl,_,_=s.slope(h);z=h+n*5
    col=green(X,Y,(84,96,50),(128,118,72)) if v>.45 else bl(green(X,Y,(112,108,74),(120,112,92)),lin((120,112,102)),np.full(X.shape,.5));col=bl(col,rock(X,Y,h,.55),np.maximum(sm(.65,1.15,sl),sm(6.5,10,z)));col=bl(col,lin((132,126,118))*(.6+.8*fbm(X*2,Y*2,5)[...,None]),np.maximum(mor/1.2,sm(4,0,np.where(Y<ym,99,Y-ym))*0+(sm(0,-7,zz)*sm(-26,-7,zz))*sm(9,6,x)));sn=sm(9,13,z)*sm(1.9,1.0,sl);col=bl(col,np.array([.80,.83,.87]),sn)
    ic=lin((206,226,238))*(1-sm(.42,.86,cre)[...,None]*.0)-np.zeros(3);ic=bl(np.broadcast_to(lin((236,240,242)),col.shape),np.broadcast_to(lin((150,188,206)),col.shape),sm(.52,.22,cre)*.85);ic=bl(ic,lin((112,106,100)),np.exp(-((X-c-2.4-.6*np.sin(Y*.1))/.55)**2)*.75+np.exp(-((x-np.sqrt(np.clip((Y-front)*3,0,90)))/1.2)**2)*.4);ic=bl(ic,lin((150,198,214)),sm(2.0,.3,zz)*.7);ic=bl(ic,np.array([.82,.85,.89]),sm(22,48,zz)*.8);col=np.where(on[...,None],ic,col)
    s.land(h,col,rough=np.where(on,.45,.93),fine=2.6,bump=1.3);bb=np.where(on,h+.3,h)
    if v>.34:s.water(np.where(Y>ym-.5,bb,50),-.15,deep=(28,104,116),shal=(120,186,182),k=.9,wave=.16,ws=1.4,rough=.04)
    den=sm(1.3,.8,sl)*sm(.38,.54,fbm(X*.12+3,Y*.12+8,5))*(~on)*(h>.4)*(h<8)*(zz<-9)*sm(.3,.7,v)*(mor<.2);s.forest(h,den,46000,.95,kinds=(2,3),seed=4);s.cam((-2.5,-13,10.5),(1.6,30,3.6),50);return s
def coast(v,**k):
    s=Scene(el=33,az=-115,**k);X,Y=s.grid(-46,50,-26,84,1100,1200);n=fbm(X*.11,Y*.11,6)-.5;n2=fbm(X*.5,Y*.5,5)-.5;L=mix(24,5,sm(0,1,v));back=mix(0,5,v);co=20+back+3.5*np.sin(X*.13)+n*5+n2*1.1;hw=mix(6.2,3.4,v)*(1+.0*Y);hd=np.maximum(np.abs(X-6-n*2)-hw+n2*.9,(co-L)-Y+n2*1.0);D=np.minimum(co-Y,hd);land=sm(1.25,-.35,D+n2*.5)
    top=6.2+fbm(X*.06,Y*.06,5)*2.2+sm(20,80,Y)*5;st=np.zeros(X.shape)
    if v>.30:
        for (sx,sy,r,a) in((6.5,5.5,2.1,.30),(7.6,-1.5,1.6,.55)):
            if v>a+.05 and sy<20+back-L+4: 
                q=np.hypot(X-sx,(Y-sy)*.9)+n2*1.0;fade=1-sm(.90,1.02,v)*(sy<0)*.75;st=np.maximum(st,sm(r+.7,r-.4,q)*fade*(.95 if sy>0 else .8))
    pl=.9*sm(5,0,D)*(fbm(X*.6,Y*.6,5)-.12)-.35;h=mix(-3.2+pl*1.8+2.6*sm(7,0,D),top,land);h=np.maximum(h,mix(-3,top*.86+n2*.8,st));h=h+fbm(X*1.3,Y*1.3,5)*.14;sl,_,_=s.slope(h);cl=sm(1.0,2.0,sl);h=h+cl*(fbm(X*1.6,h*1.4+Y*.3,5)-.5)*.5;lay=.5+.5*np.sin(h*3.1+n*4);cc=lin((214,196,164))*(.55+.5*lay[...,None])*(.6+.7*fbm(X*1.2,h*2,5)[...,None]);cc=bl(cc,lin((92,84,74)),sm(.9,.1,h));col=green(X,Y,(92,112,52),(136,130,72));col=bl(col,cc,np.maximum(cl,sm(1.4,.6,h)));s.land(h,col,fine=3.4,bump=1.6)
    di=np.minimum(D,np.where(st>.01,0,9));w1=sm(.55,.75,.5+.5*np.sin(D*1.5+n*9+n2*3))*sm(9,1,D);fo=np.clip(sm(1.5,.2,np.where(land>.02,0,D))*(.3+1.1*fbm(X*1.2,Y*1.2,5))+w1*sm(.45,.62,fbm(X*1.7,Y*1.7,5)),0,1);fo=np.maximum(fo,np.exp(-np.clip(cKDTree(np.stack([X[(st>.4)],Y[(st>.4)]],1)[::23]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape) if (st>.4).any() else np.full(X.shape,9.),0,9)*1.6)*(.3+fbm(X*1.4,Y*1.4,5)));s.water(h,0.,deep=(8,58,80),shal=(64,158,158),k=.75,wave=.85,ws=.55,foam=np.clip(fo,0,1),rough=.08)
    den=sm(.48,.62,fbm(X*.13+3,Y*.13+8,5))*(land>.98)*(sl<.6)*(Y>co+3);s.forest(h,den*.8,20000,1.1,kinds=(0,1,2),seed=5);s.cam((-19,-21,10.5),(7,14,2.6),50);return s
def dunes(v,**k):
    s=Scene(el=21,az=-78,haze=(230,210,180),clouds=.12,**k);X,Y=s.grid(-46,46,-14,88,1300,1300);bar=np.zeros(X.shape);r=np.random.default_rng(5)
    for i in range(26):
        cx,cy=r.uniform(-40,40),r.uniform(4,80);z=r.uniform(.8,1.7);x=(X-cx)/(5.2*z);y=(Y-cy)/(6*z);u=x+.55*y*y;bod=np.clip(1-(u*u*.9+y*y),0,1)**.8*sm(.38,.18,u-.12) ;bar=np.maximum(bar,bod*2.0*z)
    w=X*.30+2.1*fbm(X*.035,Y*.045,4)+.5*np.sin(Y*.09);p=w-np.floor(w);tr=np.where(p<.72,(p/.72)**1.25,np.clip((1-p)/.28,0,1));tr=tr*(1.5+2.6*fbm(X*.04+4,Y*.05,4));q=sm(.25,.8,v);h=mix(bar+.5*fbm(X*.05,Y*.05,4),tr,q)+fbm(X*.03,Y*.03,4)*3;from scipy.ndimage import gaussian_filter as gf;h=erode(gf(h,2.2),s.cell,30,tal=.62);h=gf(h,1.3);gy,gx=np.gradient(h,s.cell);lee=sm(.35,.55,-gx);h=h+(1-lee)*.013*np.sin((X*1.0+.55*np.sin(Y*.5)+1.4*fbm(X*.25,Y*.25,4)+gx*1.2)*17)
    n=fbm(X*.2,Y*.2,5)[...,None];col=lin((214,156,92))*(.82+.36*n);col=bl(col,lin((226,176,116)),lee*.5);s.land(h,col,rough=np.full(X.shape,.97),fine=9,bump=.25);s.cam((-9,-13,7.6),(3,20,1.),46);return s
# ---------- buildings ----------
def bld0(name,w,d,h,wall,roof=None,fl=.32,rh=.5):
    V=[];F=[];M=[]
    def q(a,m):i=len(V);V.extend(a);F.append(tuple(range(i,i+len(a))));M.append(m)
    x,y=w/2,d/2;q([(-x,-y,-1),(x,-y,-1),(x,-y,h),(-x,-y,h)],0);q([(x,-y,-1),(x,y,-1),(x,y,h),(x,-y,h)],0);q([(x,y,-1),(-x,y,-1),(-x,y,h),(x,y,h)],0);q([(-x,y,-1),(-x,-y,-1),(-x,-y,h),(-x,y,h)],0)
    if roof:
        o=.08;r=h+rh*d;q([(-x-o,-y-o,h-.05),(x+o,-y-o,h-.05),(x+o,0,r),(-x-o,0,r)],1);q([(x+o,y+o,h-.05),(-x-o,y+o,h-.05),(-x-o,0,r),(x+o,0,r)],1);q([(x,-y,h),(x,y,h),(x,0,r)],0);q([(-x,y,h),(-x,-y,h),(-x,0,r)],0)
    else:q([(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h)],3);q([(-x*.4,-y*.4,h),(x*.3,-y*.4,h),(x*.3,-y*.4,h+.22),(-x*.4,-y*.4,h+.22)],3);q([(-x*.4,-y*.4,h+.22),(x*.3,-y*.4,h+.22),(x*.3,y*.4,h+.22),(-x*.4,y*.4,h+.22)],3)
    n=max(1,int(h/fl));e=.006
    for f in range(n):
        z0=f*h/n+.28*h/n;z1=f*h/n+.80*h/n
        for (L,ax,sg) in((w,0,-1),(w,0,1),(d,1,-1),(d,1,1)):
            m=max(2,int(L/.30))
            for i in range(m):
                a=-L/2+(i+.24)*L/m;b=-L/2+(i+.76)*L/m;o=(d if ax==0 else w)/2+e
                p=[(a,sg*o,z0),(b,sg*o,z0),(b,sg*o,z1),(a,sg*o,z1)] if ax==0 else [(sg*o,a,z0),(sg*o,b,z0),(sg*o,b,z1),(sg*o,a,z1)];q(p,2)
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F)
    for c,ro,me_ in((wall,.8,0),(roof or (120,120,118),.75,0),((22,34,44),.08,0),((150,148,142),.9,0)):
        m=bpy.data.materials.new(name);b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=ro;me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(M,'i4'));me.update();return me
import buildings;bld=buildings.bld
def houses():return [bld('h1',1.5,1.,.7,(232,224,208),(150,74,52)),bld('h2',1.3,1.1,.9,(214,196,170),(118,70,54)),bld('h3',1.8,1.,.65,(240,238,230),(92,92,98)),bld('h4',1.2,1.,1.,(206,214,214),(140,82,58))]
def towers():return [bld('t1',1.2,1.1,3.2,(220,214,202)),bld('t2b',1.4,1.,2.2,(182,120,92)),bld('t3',1.1,1.1,4.2,(204,210,214)),bld('t4',1.6,1.1,1.6,(230,222,206)),bld('t5x',1.15,1.05,3.7,(198,186,168)),bld('t6q',1.3,1.1,2.7,(214,206,190))]
def dam(v,**k):
    s=Scene(el=46,az=-150,**k);X,Y=s.grid(-44,44,-26,90,1050,1200);c=2.2*np.sin(Y*.06);x=np.abs(X-c);n=fbm(X*.12,Y*.12,6)-.5;h=15*np.clip((x+n*4)/22,0,1.4)**1.7+rid(X*.05+2,Y*.05,7)*6*sm(6,22,x)+Y*.035-.4+fbm(X*.7,Y*.7,5)*.3+rid(X*.03,Y*.03,7)*18*sm(60,90,Y)*sm(2,16,x);d=x;h=mix(h,-.75+Y*.035,np.exp(-(d/1.25)**4));h=erode(h,s.cell,12);sl,_,_=s.slope(h);Yd=14;lev=mix(0,8.2,sm(.08,1,v))+.2;on=v>.05
    col=green(X,Y);col=bl(col,rock(X,Y,h,.8),sm(.8,1.3,sl+n*.5));rng2=np.random.default_rng(3)
    if on:col=bl(col,lin((170,152,122)),(Y>Yd)*sm(lev+.9,lev+.2,h)*.9)
    s.land(h,col,fine=3.2,bump=1.4);ya=Yd-1.+3.2*np.clip(1-((X-2.2*math.sin(Yd*.06))/21)**2,0,1);dn=np.where(Y>Yd,lev,-99) if on else np.full(X.shape,-99.);riv=-.38+Y*.035;hr=np.where((Y>Yd) & on,60,h);s.water(np.where(d<2.4,hr,60),riv,k=1.8,wave=.4,ws=1.8)
    if on:
        s.water(np.where(Y>ya,h,60),lev,deep=(12,58,70),shal=(70,140,134),k=.7,wave=.22,ws=1.);T=9.4;V=[];F=[];N=64
        for i in range(N+1):
            u=i/N*2-1;bx=u*21+c[0,0]*0+2.2*math.sin(Yd*.06);by=Yd+3.2*(1-u*u)-1.0
            V+=[(bx,by+.45,-3),(bx,by+.45,T),(bx,by-.45,T),(bx,by-2.6,-3)]
        for i in range(N):
            a=i*4;b=a+4;F+=[(a,b,b+1,a+1),(a+1,b+1,b+2,a+2),(a+2,b+2,b+3,a+3)]
        me=bpy.data.meshes.new('dam');me.from_pydata(V,[],F);m=bpy.data.materials.new('conc');t=nt(m);b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.85;q=t.nodes.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=.6;q.inputs['Detail'].default_value=9;co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,1,.35);t.links.new(co.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],q.inputs['Vector']);r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*lin((120,116,108)),1);r.color_ramp.elements[1].color=(*lin((206,202,192)),1);r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7;t.links.new(q.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color']);me.materials.append(m);s.sc.collection.objects.link(bpy.data.objects.new('dam',me))
    P=[];hs=[]
    for i in range(400):
        px,py=rng2.uniform(-9,9),rng2.uniform(Yd+5,Yd+26);ii=int((px+44)/88*1049);jj=int((py+26)/116*1199)
        if 1.8<abs(px-2.2*math.sin(py*.06))<7.5 and sl[jj,ii]<.55 and all((px-a)**2+(py-b)**2>4 for a,b,_ in P):P.append((px,py,h[jj,ii]+.12))
    P=P[:26];s.scatter(houses(),P,np.full(len(P),1.),seed=2);den=sm(.95,.6,sl)*sm(.38,.54,fbm(X*.12+3,Y*.12+8,5))*(d>3)*(h>np.where((Y>Yd-3)&on,lev+.8,-9))
    for a,b,_ in P:den=den*((X-a)**2+(Y-b)**2>1.8)
    den=den*(((np.abs(Y-Yd-1)>3.4)|(d>20)) if on else 1);s.forest(h,den,42000,1.05,kinds=(0,1,2,3),seed=4);s.cam((-12,-24,21),(1.5,18,3.4),44);return s
def sealevel(v,**k):
    s=Scene(el=40,az=-140,**k);X,Y=s.grid(-46,46,-30,84,1100,1200);n=fbm(X*.10,Y*.10,6)-.5;sh=Y-4-2.6*np.sin(X*.10)-n*5;h=np.where(sh<0,np.maximum(-4,sh*.16),.02+sh*.075+np.clip((sh-28)/22,0,2)**2*3.2*(.5+fbm(X*.08,Y*.08,5)))+fbm(X*.8,Y*.8,5)*.07-.03;lev=v*2.4;sl,_,_=s.slope(h);col=green(X,Y,(100,116,58),(140,134,84));sand=lin((222,202,158))*(.8+.35*fbm(X*2,Y*2,4)[...,None]);col=bl(col,sand,sm(.42,.2,h+n*.3))
    gx=np.abs((X/5.6)%1-.5)*5.6;gy=np.abs(((Y-6)/6.4)%1-.5)*6.4;road=((2.8-gx<.32)|(3.2-gy<.32))&(sh>4)&(sh<34);col=np.where(road[...,None],lin((104,102,100))*(.8+.4*fbm(X*3,Y*3,3)[...,None]),col);s.land(h,col,fine=3.6,bump=.9)
    r=np.random.default_rng(9);A=[];B=[]
    for i in range(-8,8):
        for j in range(0,6):
            for a in(-1.45,0,1.45):
                for b in(-1.35,1.35):
                    x=(i+.5)*5.6+a+r.uniform(-.15,.15);y=6+(j+.5)*6.4+b+r.uniform(-.2,.2)
                    if abs(x)>45 or r.random()<.14:continue
                    ii=int((x+46)/92*1099);jj=int((y+30)/114*1199);q=sh[jj,ii]
                    if q<4.4 or q>33:continue
                    (B if (r.random()<.30 and q<17) else A).append((x,y,h[jj,ii]))
    s.scatter(houses(),A,np.full(len(A),.78),rot=np.zeros(len(A))+np.where(r.random(len(A))<.3,1.5708,0),seed=2);s.scatter(towers(),B,np.full(len(B),.95)*r.uniform(.7,1.15,len(B)),rot=np.zeros(len(B)),seed=3);den=np.where((sh>4)&(sh<34),.10*(~road)*((np.minimum(np.abs(gx),9)>.0)),0)+(sh>34)*sm(.40,.55,fbm(X*.12+3,Y*.12+8,5));pt=np.array(A+B)[:,:2];dd=cKDTree(pt).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);s.forest(h,den*(dd>1.0),46000,.95,kinds=(0,1),seed=4)
    fo=np.clip(np.exp(-((lev-h-.05)/.07)**2)*(.35+fbm(X*1.1,Y*1.1,5)),0,1)*.9;D=np.clip(lev-h,0,9);w1=sm(.72,.9,.5+.5*np.sin(sh*1.5+n*9))*sm(-9,-1,sh-lev*13)*(sh<lev*13);fo=np.maximum(fo,w1*sm(.45,.62,fbm(X*1.7,Y*1.7,5))*.8);s.water(h,lev,deep=(10,66,88),shal=(86,164,156),k=.9,wave=.5,ws=.8,foam=fo);s.cam((-15,-29,14),(3,12,.5),46);return s
def deforest(v,**k):
    s=Scene(el=42,az=-60,**k);X,Y=s.grid(-66,66,-34,110,1100,1200);x=(X+70)*1.15;ry=22+5*np.sin(X*.045);al=np.abs(Y-ry);i=np.round((X+66)/13);sx=i*13-66;rr=np.random.default_rng(4).random(40);ds=np.abs(X-sx-1.8*np.sin(Y*.10+sx));L=26+18*rr[np.clip(i.astype(int),0,39)];e=(fbm(X*.35,Y*.35,5)-.3)*.5;st=(X+66)/132*.4;q=st+al*.115+e;q=np.minimum(q,np.where(al<L,st+.10+al/L*.32+ds*.14+e,9));cut=(q<v*1.02)&(v>.01);riv=np.abs(Y-(64+8*np.sin(X*.05)+4*np.sin(X*.13)));h=.6+fbm(X*.04,Y*.04,6)*2.2+fbm(X*.8,Y*.8,4)*.12;h=mix(h,-.6,np.exp(-(riv/2.4)**4));road=(al<.45)&(st<v*.6+.02)&(v>.01);h=h+rid(X*.02,Y*.02,7)*14*sm(82,108,Y)
    u=(np.floor(X/4.3+np.floor(Y/3.6)*.37)*7+np.floor(Y/3.6)*3)%4;F=np.stack([lin(c) for c in((134,146,72),(178,158,96),(112,134,62),(164,112,74))])[u.astype(int)%4];F=F*1.0*(.65+.7*fbm(X*.9,Y*.9,5)[...,None]);furrow=(1+.12*np.sin(X*5+np.floor(Y/3.6)))[...,None];col=np.where(cut[...,None],F*furrow,lin((52,62,30))*(.7+.6*fbm(X,Y,4)[...,None]));fresh=sm(.06,0,v*1.02-q)*cut;col=bl(col,lin((138,88,58)),fresh*.8);col=np.where(road[...,None],lin((196,150,108)),col);s.land(h,col,fine=3,bump=1.);s.water(h,0.2,deep=(44,62,48),shal=(110,112,80),k=1.8,wave=.2,ws=1.);den=(~cut)*(riv>3.0)*(~road)*1.;s.forest(h,den+cut*.006,75000,1.75,kinds=(0,1,0,1),seed=5);s.cam((-16,-37,31),(-3,20,0),46);return s
def biomes(v,**k):
    n=round(v*6);el=(22,24,34,38,40,30,44)[n];s=Scene(el=el,az=-60,clouds=(.35,.3,.55,.5,.05,.45,.95)[n],**k);X,Y=s.grid(-46,46,-12,96,1000,1100);R=rid(X*.03+3,Y*.03,7)*sm(34,90,Y);h=fbm(X*.05,Y*.05,6)*2.4+fbm(X*.9,Y*.9,5)*.13+R*(18,14,2,8,9,2,12)[n]+(0,0,0,0,0,0,0)[n];riv=np.abs(X-5*np.sin(Y*.09)-6-Y*.08)
    wet=n in(0,1,3,6);
    if wet:h=mix(h,-.5,np.exp(-(riv/(2.6 if n!=0 else 2.2))**2.2)*sm(56,40,Y))
    if n==0:h=mix(h,h-.7,sm(.60,.68,fbm(X*.12+2,Y*.16,4)))
    sl,_,_=s.slope(h);m=fbm(X*.2+4,Y*.2,5);C=[((132,112,70),(120,74,48)),((92,96,62),(120,112,78)),((178,164,88),(140,146,78)),((84,104,48),(110,120,60)),((206,158,108),(178,122,84)),((196,164,86),(168,148,78)),((58,84,36),(76,98,46))][n];col=green(X,Y,*C);col=bl(col,rock(X,Y,h,.9 if n==4 else 0,*((196,138,98),(140,86,62)) if n==4 else (RK,RK2)),sm(.7,1.2,sl))
    if n<2:col=bl(col,np.array([.8,.83,.87]),np.maximum(sm(4.5,7.5,h+m*2)*sm(1.6,.9,sl),(sm(.52,.60,m)*.85 if n==0 else 0)))
    s.land(h,col,fine=4,bump=1.3);lv=.35 if n==0 else .02
    if wet or n==0:s.water(h,lv,deep=(18,48,56),shal=(92,110,90),k=1.6,wave=.2,ws=1.6)
    ok=(sl<.8)*((riv>2.6) if wet else 1)*(h>lv+.12);f=fbm(X*.10+3,Y*.10+8,5);r=[None,(sm(.30,.42,f)*.9,60000,1.6,(2,3)),(sm(.70,.74,f)*.2,3000,1.5,(0,1)),(sm(.33,.46,f),52000,2.1,(0,1,4)),None,(np.full(X.shape,.05),9000,2.3,(1,0)),(np.ones(X.shape),75000,3.0,(0,1))][n]
    if r:s.forest(h,ok*r[0]*(np.hypot(X,Y+12)>4),r[1],r[2],kinds=r[3],seed=6)
    if n in(0,2,4,5):
        a={0:(16000,.075,.5),2:(130000,.55,1),4:(420,.26,.4),5:(120000,.75,1)}[n];rr=np.random.default_rng(4);T=[]
        if n in(2,5):
            for kk in range(4):
                V=[];F=[]
                for b in range(26):
                    an=rr.uniform(0,6.28);ox,oy=rr.normal(0,.16,2);le=rr.uniform(.6,1.);bx,by=math.cos(an)*.35*le,math.sin(an)*.35*le;w=.013;px,py=-math.sin(an)*w,math.cos(an)*w;i=len(V);V+=[(ox-px,oy-py,0),(ox+px,oy+py,0),(ox+bx*.4+px*.7,oy+by*.4+py*.7,le*.6),(ox+bx*.4-px*.7,oy+by*.4-py*.7,le*.6),(ox+bx,oy+by,le)];F+=[(i,i+1,i+2,i+3),(i+3,i+2,i+4)]
                me=bpy.data.meshes.new('tuft');me.from_pydata(V,[],F);mt=bpy.data.materials.new('tuft');b=nt(mt).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(((186,166,92),(168,160,82),(204,178,104),(150,150,78))[kk]),1);b.inputs['Roughness'].default_value=.7;me.materials.append(mt);T.append(me)
        else:T=[s.kinds()[1],s.kinds()[0]]
        D=np.exp(-np.clip(Y+12,0,99)/(16 if n in(2,5) else 30));r0=rr;N=a[0];fx=(r0.random(N)-.5)*(1+0)*1.;yy=-11+(r0.random(N)**2.2)*50;xx=fx*(16+(yy+12)*1.5);ii=np.clip(((xx+46)/92*999).astype(int),0,999);jj=np.clip(((yy+12)/108*1099).astype(int),0,1099);K=h[jj,ii]>lv+.05 if n==0 else np.ones(N,bool);s.scatter(T,np.stack([xx,yy,h[jj,ii]-.02],1)[K],(a[1]*(.6+.7*r0.random(N)))[K],seed=8)
    s.cam((-2,-11.5,(3.0,4.2,2.5,4.4,3.2,2.9,7.5)[n]),(2.,20,(2.0,2.6,1.8,2.4,2.4,2.2,3.2)[n]),50);return s
def citygrow(v,**k):
    s=Scene(el=38,az=-135,**k);X,Y=s.grid(-60,60,-36,96,1200,1300);h=fbm(X*.04,Y*.04,5)*1.2*sm(10,40,np.hypot(X,Y-14))+rid(X*.02,Y*.02,7)*16*sm(66,94,Y)+fbm(X*.8,Y*.8,4)*.06;C=np.hypot(X,Y-14);E=mix(3.6,37,v);rx=np.abs(X);ry=np.abs(Y-14);near_r=np.minimum(rx,ry);De=C*(1-.28*np.exp(-near_r/4));inc=(De+ (fbm(X*.12,Y*.12,4)-.5)*6*min(1,v*3)<E)
    gx=np.abs((X/4.2)%1-.5)*4.2;gy=np.abs(((Y-14)/4.2)%1-.5)*4.2;st=((gx<.26)|(gy<.26))&inc;mainr=(rx<.42)|(ry<.42);u=(np.floor(X/7+np.floor(Y/6)*.41)*7+np.floor(Y/6)*3)%5;F=np.stack([lin(c) for c in((132,148,72),(196,176,104),(110,134,62),(150,128,84),(156,164,92))])[u.astype(int)%5]*(.7+.6*fbm(X*.9,Y*.9,5)[...,None])*(1+.10*np.sin(X*6+u))[...,None];col=F;col=np.where(inc[...,None],lin((124,132,88))*(.75+.5*fbm(X,Y,4)[...,None]),col);col=np.where((inc&(De<E*.45))[...,None],lin((150,146,138))*(.8+.3*fbm(X,Y,4)[...,None]),col);col=np.where((st|mainr)[...,None],lin((92,92,92)),col);col=bl(col,green(X,Y),sm(62,70,Y));s.land(h,col,fine=3.4,bump=.8)
    r=np.random.default_rng(9);A=[];TT=[];TH=[]
    for i in range(-10,10):
        for j in range(-9,12):
            for a in(-1.1,.0,1.1):
                for b in(-1.,1.):
                    q=r.random(4);x=(i+.5)*4.2+a;y=14+(j+.5)*4.2+b
                    if abs(x)>59 or not -35<y<62:continue
                    ii=int((x+60)/120*1199);jj=int((y+36)/132*1299)
                    if not inc[jj,ii] or q[0]<.10:continue
                    d=math.hypot(x,y-14);hh=math.exp(-d/mix(2.,8.5,v))*mix(.2,6.2,v)*(.5+q[1]*.9)
                    if hh>.42 and a!=0 or hh>1.1:TT.append((x,y,h[jj,ii]));TH.append(max(.42,hh))
                    else:A.append((x,y,h[jj,ii]))
    s.scatter(houses(),A,np.full(len(A),.72),rot=np.where(r.random(len(A))<.4,1.5708,0.),seed=2)
    if TT:
        # each height class gets its own model so floors keep a sensible size
        TT=np.array(TT);TH=np.array(TH);cls=np.digitize(TH,(.8,1.6,2.6,3.8));W_=((226,218,204),(190,152,128),(204,206,204),(176,176,172),(216,202,178))
        for q in range(5):
            w=cls==q
            if w.any():
                H_=(.9,1.9,3.2,5.,7.4)[q];ms=[bld(f'c{q}{z}',1.15-.1*z,1.05,H_*(.85+.2*z),W_[int(q+z*3)%5],fl=.30) for z in(0,1,2,.3,1.3,1.7)];s.scatter(ms,TT[w],np.full(w.sum(),.95),rot=r.integers(0,4,w.sum())*1.5708,seed=5+q)
    cr=np.random.default_rng(21);cp=[];ca=[]
    for _ in range(5200):
        a=cr.random()<.5;k=cr.integers(-13,14)*4.2;t=cr.uniform(-34,58);sd=cr.choice((-1,1))*.13;x,y=((k+sd),t) if a else (t*1.0,14+k+sd)
        if abs(x)>58 or not -34<y<60:continue
        ii=int((x+60)/120*1199);jj=int((y+36)/132*1299)
        if (inc[jj,ii] or abs(k)<.1) and all((x-p[0])**2+(y-p[1])**2>.22 for p in cp[-70:]) and cr.random()<.14+.5*math.exp(-math.hypot(x,y-14)/12):cp.append((x,y,h[jj,ii]+.01));ca.append((1.5708 if sd>0 else -1.5708) if a else (3.1416 if sd>0 else 0))
    if cp:s.scatter(buildings.cars(),np.array(cp),np.full(len(cp),.42),rot=np.array(ca),seed=8)
    den=np.where(inc,.05*(~st)*(De>E*.4),.012)+(~inc)*(fbm(X*.13+3,Y*.13+8,5)>.60)*.7+sm(62,72,Y)*.5;den=den*(~mainr);P=np.array(A+[tuple(t) for t in TT])[:,:2];dd=cKDTree(P).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);s.forest(h,den*(dd>.8),46000,.95,kinds=(0,1),seed=4);s.cam((-19,-27,20),(1.5,16,1.),44);return s
def watercycle(v,**k):
    s=Scene(el=40,az=-140,clouds=1.15,**k);X,Y=s.grid(-62,62,-30,112,1200,1300);n=fbm(X*.08,Y*.08,6)-.5;sh=Y-2-5*np.sin(X*.05+.5)-n*9;m=sm(34,78,Y+X*.12);h=np.where(sh<0,np.maximum(-4,sh*.25),.05+np.clip(sh,0,9)*.06+fbm(X*.06,Y*.06,6)*3.2*sm(3,24,sh))+rid(X*.032+1.3,Y*.032+.4,8)*30*m+fbm(X*.8,Y*.8,5)*.12;h=erode(h,s.cell,14,tal=1.1);pts=[(9,-2),(8,5),(3,12),(7,20),(1,28),(5,37),(0,47),(4,58)];from scipy.interpolate import splprep,splev;P=np.stack(splev(np.linspace(0,1,200),splprep(np.array(pts,float).T,s=0,k=3)[0]),1);d,t,_=near(P,X,Y);lv=np.clip((t-.12)*1.,0,1)*3.4+.02;w=mix(2.3,.8,t);h=np.where((d<w*5)&(sh>-3),np.minimum(h,lv+.12+np.clip(d-w,0,99)*.34),h);h=mix(h,lv-.6,np.exp(-(d/w)**4)*(sh>-3));sl,_,_=s.slope(h);z=h+n*5
    col=green(X,Y,(86,108,50),(122,126,66));col=bl(col,rock(X,Y,h),np.maximum(sm(.95,1.5,sl),sm(9,14,z)));col=bl(col,np.array([.83,.86,.9]),sm(12.5,16.5,z)*sm(2.2,1.2,sl));col=bl(col,lin((214,196,152)),sm(.42,.1,h)*sm(10,3,sh));s.land(h,col,fine=3,bump=1.4)
    D=np.clip(-h,0,9);fo=np.clip(sm(.35,.02,D)*(h<.02)*(.2+fbm(X*1.1,Y*1.1,5)),0,1);s.water(np.where(sh<3,h,60),.02,deep=(10,62,86),shal=(80,164,156),k=.8,wave=.6,ws=.7,foam=fo);s.water(np.where((d<w*1.35)&(sh>-1),h,60),lv,k=1.7,wave=.3,ws=1.4);den=sm(1.3,.8,sl)*sm(.40,.55,fbm(X*.10+3,Y*.10+8,5))*(h>.6)*(h<11)*(d>w*1.7);s.forest(h,den,60000,1.25,kinds=(0,1,2,3),seed=4);s.cam((-13,-29,12.5),(3,30,6.2),52);return s
# ---------- cutaways: land behind, sliced Earth in front ----------
def wall(s,x0,x1,top,bot,strat,nx=1500,nz=560,emis=None,push=None,rough=None,bump=1.5,dim=.62):
    """front face at y=0. top(x) heights; strat(x,z) linear colour; push(x,z) moves the face back to hollow caves"""
    x=np.linspace(x0,x1,nx);t=np.linspace(0,1,nz)[:,None]**1.05;T=top(x)[None,:];Z=T+(bot-T)*t;XX=np.broadcast_to(x,Z.shape).copy();keep=(s.X,s.Y);n=fbm(XX*.55,Z*.55+9,6)-.5
    s.X=XX;s.Y=.55*n*sm(0,.06,t)+(push(XX,Z) if push else 0);s.land(Z,strat(XX,Z,n)*dim,rough=None if rough is None else rough(XX,Z),emis=emis(XX,Z,n) if emis else None,fine=2.6,bump=bump);s.X,s.Y=keep
def layers(z,n,cols,th,seed=0.):
    q=z/th+n*.55;i=np.floor(q).astype(int);f=q-i;C=np.array([lin(c) for c in cols]);a=C[i%len(cols)];g=(.72+.55*vn(np.zeros_like(z)+i*7.3,q*3))[...,None];return a*g*(1-.45*np.exp(-(np.minimum(f,1-f)/.05)**2))[...,None]
STR=((150,122,94),(120,98,80),(176,150,114),(104,90,80),(158,130,98),(132,106,84))
def tex(a,x,z,k=.9):return a*(.62+.8*fbm(x*k+3,z*k,6))[...,None]
LAVA=np.array([1.,.17,.004])
def cut(s,**k):s.cam((0,-60,23),(0,0,-1.6),47)
def subduct(v,**k):
    s=Scene(el=42,az=-148,**k);X,Y=s.grid(-72,72,0,96,1500,1000);n=fbm(X*.10,Y*.10,6)-.5;VS=[(10.6,2.,1.),(12.2,19.,.92),(9.8,38.,1.),(13,60.,.95)]
    def H(X,Y,n):
        sh=sm(-6.2,3.5,X+n*4+1.2*np.sin(Y*.12));h=mix(-3.5-2.2*np.exp(-((X+4.6)/2.4)**2),.7+n*2.2,sh);r=rid(X*.075+2,Y*.075,7);h=h+sh*v*(r*5.2*np.exp(-((X-11)/8.5)**2));
        for a,b,q in VS:
            d=np.hypot(X-a,Y-b)*(1+.25*n);an=np.arctan2(Y-b,X-a);c=11.5*q*v*np.clip(1-d/9.6,0,1)**1.5;h=np.where(c>0,np.maximum(h,h*sm(3,9.6,d)+c-rid(an*4+9,d*.2+a,4)*.9*v*sm(.8,3,d)*sm(10,5,d)),h)-.9*v*np.exp(-(d/.8)**4)
        return h
    h=H(X,Y,n)+fbm(X*.9,Y*.9,5)*.16;sl,_,_=s.slope(h);z=h+n*3;col=green(X,Y,(92,108,54),(132,128,74));col=bl(col,rock(X,Y,h),np.maximum(sm(.8,1.3,sl),sm(3.4,5,z)));col=bl(col,np.array([.84,.87,.9]),sm(6.6,8.4,z)*sm(2.4,1.3,sl));col=bl(col,lin((206,188,146)),sm(.5,.1,h));col=bl(col,lin((90,104,104)),sm(-.4,-2,h));s.land(h,col,fine=3,bump=1.4);s.water(h,-.1,deep=(8,52,76),shal=(70,150,150),k=.6,wave=.5,ws=.9,foam=np.clip(sm(.35,.05,-.1-h)*(h<-.1)*(.2+fbm(X*1.2,Y*1.2,5)),0,1))
    den=sm(.9,.5,sl)*sm(.42,.56,fbm(X*.13+3,Y*.13+8,5))*(h>.6)*(z<3.6);s.forest(h,den,30000,.85,kinds=(0,1,2,3),seed=4)
    hx=lambda x:np.interp(x,X[0],h[0]);top=lambda x:np.maximum(hx(x),-.1)
    D=lambda x:np.where(x<-4.6,-3.6,-3.6-.5*(np.sqrt((x+4.6)**2+9)-3)*1.55);mov=v*16
    def st(x,z,n):
        d=D(x);g=d-z;c=tex(np.broadcast_to(lin((132,46,20)),x.shape+(3,)),x,z,.35);c=bl(c,lin((168,62,22)),sm(-9,-19,z));ct=-7.2+n*1.2-1.6*v*np.exp(-((x-10)/9)**2);wed=(z>d)&(x>-4.6);c=np.where(wed[...,None],tex(np.broadcast_to(lin((136,64,40)),x.shape+(3,)),x,z,.4),c)
        cc=layers(z-1.3*v*np.sin(x*.55)*sm(2,14,x),n,STR,1.05);c=np.where((wed&(z>ct))[...,None],cc,c);pl=(g>0)&(g<2.7);b=tex(np.broadcast_to(lin((70,76,86)),x.shape+(3,)),x-mov,z,1.);j=np.abs(((np.where(x<-4.6,x,x*1.2+.9)-mov)/2.6)%1-.5);b=b*(1-.5*(j<.03))[...,None];b=np.where((g<.45)[...,None],tex(np.broadcast_to(lin((146,136,112)),x.shape+(3,)),x-mov,z),b);c=np.where(pl[...,None],b,c)
        w=(z>hx(x));f=sm(-.1,-5,z)[...,None];return np.where(w[...,None],lin((58,142,158))*(1-f)+lin((10,58,84))*f,c)
    def mag(x,z,n):
        a=VS[0][0];q=np.zeros_like(x)
        if v>.12:
            w=.32+.9*np.exp(-((z+4.6)/1.5)**2)*min(1,v*1.4);q=sm(w+.22,w-.12,np.abs(x-a+np.sin(z*.8)*.35+n*.5))*(z>-8.4)*(z<hx(x)-.02)
            for i in range(9):
                f=(i*.37)%1;bx=a-1.5+3.4*((i*.618)%1);bz=-8.2+f*2.6;q=np.maximum(q,sm(.75,.45,np.hypot(x-bx,(z-bz)*.75)+n*.7)*min(1,v*2)*(D(x)<z-.2))
        return q
    def em(x,z,n):
        q=mag(x,z,n);deep=sm(-10,-20,z)*(D(x)-2.7>z);return q[...,None]*LAVA*1.05+deep[...,None]*np.array([.34,.05,.002])*(.5+fbm(x*.3,z*.3,5))[...,None]
    wall(s,-46,46,top,-24,st,emis=em);cut(s);return s
def rift(v,**k):
    s=Scene(el=42,az=-150,**k);X,Y=s.grid(-72,72,0,96,1500,1000);n=fbm(X*.10,Y*.10,6)-.5;w=5.2+v*14;c=lambda y:2.2*np.sin(y*.10);R=np.abs(X-c(Y)+c(0)+n*3.2);L=sm(w*.72,w+3.2+v*1.,R)**.9;flo=mix(-3.2,-4.4,min(1,v*4))+2.6*np.exp(-(R/3.2)**2)*sm(.25,.6,v)-.8*np.exp(-(R/.7)**2);h=mix(flo+rid(X*.2,Y*.05,5)*.5,1.5+n*3+1.6*np.exp(-((R-w-3)/3)**2),L)+rid(X*.05,Y*.05,7)*3*sm(w+6,w+20,R)+fbm(X*.9,Y*.9,5)*.15;lv=None if v<.17 else mix(-3.4,-.2,min(1,(v-.16)*3.2));sl,_,_=s.slope(h)
    col=green(X,Y,(112,116,58),(164,146,88));col=bl(col,rock(X,Y,h,1.2,(160,120,88),(110,80,64)),sm(.7,1.2,sl));col=bl(col,lin((78,82,86)),sm(-1.4,-2.6,h)*(v>.17));crk=np.exp(-(R/.35)**2)*(v>.1);s.land(h,col,fine=3,bump=1.4,emis=(crk[...,None]*LAVA*1.4) if v<.17 else None)
    if lv is not None:s.water(h,lv,deep=(8,54,78),shal=(74,152,150),k=.6,wave=.45,ws=.9)
    den=sm(.8,.45,sl)*sm(.46,.60,fbm(X*.13+3,Y*.13+8,5))*(h>.7)*.7;s.forest(h,den,26000,.85,kinds=(0,1),seed=4);hx=lambda x:np.interp(x,X[0],h[0]);top=lambda x:np.maximum(hx(x),lv) if lv is not None else hx(x)
    base=lambda x:mix(-6.6,-12.5,sm(w*.6,w*1.35,np.abs(x)))
    def st(x,z,n):
        r=np.abs(x);b=base(x)+n*.8;c=tex(np.broadcast_to(lin((132,46,20)),x.shape+(3,)),x,z,.35);c=bl(c,lin((168,62,22)),sm(-11,-20,z));cont=layers(z+.35*np.maximum(0,w+3-r)*sm(w*.8,w+2,r),n,STR,1.15);oc=tex(np.broadcast_to(lin((72,78,88)),x.shape+(3,)),x,z);oc=oc*(1-.38*((np.floor(r/2.1)%2)))[...,None];q=np.where((r<w*.95+n*1.5)[...,None],oc if v>.17 else cont*.8,cont);c=np.where((z>b)[...,None],q,c)
        if v<.3:
            for a in(w+.9,w+3.4):c=c*(1-.6*(np.abs(r-a+(z+3)*.28)<.09)*(z>b))[...,None]
        if lv is not None:
            f=sm(lv,lv-4,z)[...,None];c=np.where((z>hx(x))[...,None],lin((58,142,158))*(1-f)+lin((10,58,84))*f,c)
        return c
    def em(x,z,n):
        r=np.abs(x);q=sm(.25,-.15,r-.42-np.clip(-5.4-z,0,9)*.62+n*1.3)*(z<hx(x)-.05)*(1 if v>.1 else sm(-3,-7,z));q=q*sm(-15,-9,z)*(.55+.9*fbm(x*.7,z*.5,5));deep=sm(-10,-20,z)*(base(x)>z);return q[...,None]*LAVA*1.05+deep[...,None]*np.array([.34,.05,.002])*(.5+fbm(x*.3,z*.3,5))[...,None]
    wall(s,-46,46,top,-24,st,emis=em);cut(s);return s
def transform(v,**k):
    s=Scene(el=36,az=-120,**k);X,Y=s.grid(-56,56,-24,92,1250,1300);q=v*15;fy=16+.6*np.sin(X*.09);sd=np.where(Y<fy,1.,-1.);U=X-sd*q/2;n=fbm(U*.09,Y*.09,6)-.5;d=np.abs(Y-fy);h=1.3+n*2.2+fbm(U*.9,Y*.9,5)*.15+rid(U*.02+1,Y*.02,7)*15*sm(56,90,Y);h=h+.55*sd*np.exp(-d/3.5)*(.4+v)*.8*np.sin(X*.13+1);rx=2.2*np.sin(Y*.11)+1.;r=np.abs(U-rx);link=(d<1.1)&(np.abs(X-1)<q/2+1.4);r2=np.where(link,np.minimum(r,d*1.5),r);h=mix(h,-.75,np.exp(-(r2/2.1)**4));h=h-(.35+1.*min(1,v*3))*np.exp(-(d/.75)**2)*(r2>2.6)*(.5+fbm(X*.5,Y*.5,4));sl,_,_=s.slope(h)
    u=(np.floor(U/8)*7+np.floor((Y-fy)/7.5)*3)%5;F=np.stack([lin(c) for c in((150,154,84),(196,178,112),(120,140,70),(172,142,96),(138,150,92))])[u.astype(int)%5]*(.7+.6*fbm(U*.9,Y*.9,5)[...,None]);fld=sm(.40,.44,fbm(U*.05+9,Y*.05,4))*(Y<54);col=bl(green(U,Y,(108,116,62),(150,140,86)),F,fld);col=bl(col,lin((118,86,62)),np.exp(-(d/.9)**2)*(.35+.65*min(1,v*3)));col=bl(col,lin((190,170,130)),sm(3.4,2.4,r2));rd=np.abs(U+14);road=rd<.62;col=np.where(road[...,None],lin((96,94,92)),col);col=np.where(((rd<.05)&((Y%2.4)<1.3))[...,None],lin((235,232,220)),col);rd2=np.abs(U-17)<.4;col=np.where(rd2[...,None],lin((186,160,118)),col);s.land(h,col,fine=3.2,bump=1.2);s.water(h,-.05,deep=(24,62,68),shal=(104,130,108),k=1.6,wave=.35,ws=1.4)
    den=((fbm(U*.12+3,Y*.12+8,5)>.60)*.8+(np.abs(U-19.2)<.45)*1.)*(~road)*(~rd2)*(r2>3.2)*(d>1.2)*(sl<.8);den=np.where(np.abs(U-19.2)<.45,den*6,den);s.forest(h,np.clip(den,0,1),42000,1.05,kinds=(0,1),seed=5);rg=np.random.default_rng(3);P=[]
    for i in range(60):
        a,b=rg.uniform(-24,24),rg.uniform(-14,46);x=a+(q/2 if b<16 else -q/2)
        if min(abs(a+14),abs(a-17),abs(a-19))>1.6 and abs(a-1)>5 and abs(b-16)>2.4 and all(np.hypot(x-p[0],b-p[1])>3 for p in P):
            ii=int((x+56)/112*1249);jj=int((b+24)/116*1299);P.append((x,b,h[jj,ii]))
    s.scatter(houses(),P,np.full(len(P),1.),seed=2);s.cam((-9,-25,25),(1,17,-1),47);return s
def rubble():
    r=np.random.default_rng(2);V=[];F=[];M=[]
    for i in range(46):
        a=r.uniform(0,6.28);d=abs(r.normal(0,.42));z=max(.03,.42*(1-d))*r.random();w=r.uniform(.06,.2,3)*(1,1,.5);R=np.linalg.qr(r.normal(size=(3,3)))[0];k=len(V)
        for c in((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):V.append(tuple(R@(np.array(c)*w)+np.array([math.cos(a)*d,math.sin(a)*d,z])))
        for f in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):F.append(tuple(k+j for j in f));M.append(i%3)
    me=bpy.data.meshes.new('rub');me.from_pydata(V,[],F)
    for c in((196,186,172),(150,88,66),(120,112,104)):
        m=bpy.data.materials.new('rub');b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=.9;me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(M,'i4'));me.update();return me
def quake(v,**k):
    s=Scene(el=42,az=-148,**k);X,Y=s.grid(-72,72,0,96,1500,1000);n=fbm(X*.08,Y*.08,6)-.5;h=.7+n*1.6+fbm(X*.8,Y*.8,4)*.08+rid(X*.03,Y*.03,7)*13*sm(44,84,Y);R=v*44;dm=np.hypot(X,Y-6);rds=(np.abs((X/7.5)%1-.5)*7.5>3.35)|(np.abs((Y/7.5+.1)%1-.5)*7.5>3.35);town=Y<44;cr=np.abs(Y-6-1.6*np.sin(X*.35)-n*5);ck=np.exp(-(cr/.22)**2)*(np.abs(X)<min(13,R))*(v>.05);h=h-1.2*ck;sl,_,_=s.slope(h);col=green(X,Y,(104,120,60),(140,136,80));col=np.where((rds&town)[...,None],lin((104,102,100))*(.8+.4*fbm(X*2,Y*2,3)[...,None]),col);col=bl(col,rock(X,Y,h),sm(.8,1.3,sl));col=bl(col,lin((40,30,24)),ck);s.land(h,col,fine=3.4,bump=1.);r=np.random.default_rng(5);A=[];B=[];C=[]
    for i in range(-6,6):
        for j in range(0,6):
            for a in(-2,0,2):
                for b in(-1.7,1.7):
                    q=r.random(4);x=(i+1)*7.5-3.75+a+3.75-3.75;y=j*7.5+3.0+b
                    if y<1 or q[0]<.18:continue
                    ii=int(np.clip((x+72)/144*1499,0,1499));jj=int(np.clip(y/96*999,0,999))
                    if rds[jj,ii]:continue
                    d=math.hypot(x,y-6);p=(x,y,h[jj,ii]+.02)
                    if d<R and q[1]<.85*math.exp(-d/15):C.append(p)
                    elif q[2]<.22:B.append(p)
                    else:A.append(p)
    s.scatter(houses(),A,np.full(len(A),1.3),rot=np.where(r.random(len(A))<.4,1.5708,0.),seed=2);s.scatter(towers(),B,np.full(len(B),1.05),rot=np.zeros(len(B)),seed=3);s.scatter([rubble()],C,np.full(len(C),2.),seed=4)
    P=np.array(A+B+C)[:,:2];dd=cKDTree(P).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);s.forest(h,np.where(town,.10*(~rds),sm(.42,.56,fbm(X*.13+3,Y*.13+8,5)))*(dd>1.2)*(sl<.8)*(ck<.1),30000,.95,kinds=(0,1),seed=4);hx=lambda x:np.interp(x,X[0],h[0]);slip=min(1,v*8)*.9
    def st(x,z,n):
        f=x-(z+9)*.42;zz=z+np.where(f>0,slip,0);c=layers(zz+.05*x+.5*np.sin(x*.12),n,STR,1.7);c=np.where((z>hx(x)-.55-n*.4)[...,None],lin((84,58,38))*(.6+.8*fbm(x,z,4))[...,None],c);return c*(1-.75*(np.abs(f+n*.5)<.13)*(z<-.6))[...,None]
    wall(s,-46,46,hx,-24,st);s.cam((0,-47,21),(0,0,-1.6),48);return s
def fold(v,**k):
    s=Scene(el=40,az=-146,**k);X,Y=s.grid(-72,72,0,96,1500,1000);A=v*3.9;ft=float(np.clip((v-.62)/.38,0,1));n=fbm(X*.09,Y*.09,6)-.5;fx=lambda z:5.4+(z+4.8)*.9
    W=lambda x:np.sin(x*.225+.7);e=A*W(X+n*3+1.2*np.sin(Y*.07))*.72+ft*4.2*sm(9.6,7.2,X+n*3)*sm(-34,-4,X);h=.7+e*(1+n)+n*2+rid(X*.07,Y*.07,7)*(1.+4.6*v)*sm(-1.5,3.5,e+v*1.4)*v+fbm(X*.9,Y*.9,5)*.15;h=erode(h,s.cell,8,tal=1.1);sl,_,_=s.slope(h);z=h+n*3;col=green(X,Y,(94,112,54),(132,132,74));col=bl(col,rock(X,Y,h,.7),np.maximum(sm(.8,1.3,sl),sm(4.6,6.4,z)));col=bl(col,np.array([.84,.87,.9]),sm(6.6,8.4,z)*sm(2.2,1.2,sl));s.land(h,col,fine=3,bump=1.4);den=sm(.95,.5,sl)*sm(.40,.55,fbm(X*.13+3,Y*.13+8,5))*(z<4.4);s.forest(h,den,34000,.85,kinds=(2,3,0,1),seed=4);hx=lambda x:np.interp(x,X[0],h[0]);LC=((214,186,136),(150,92,66),(228,214,176),(98,92,96),(192,136,86),(124,134,114))
    def st(x,z,n):
        L=x<fx(z);u=z-A*W(x)*np.exp(-np.clip(-z-6,0,99)/14)-np.where(L,ft*4.2,0);c=layers(u,n*.35,LC,1.75);c=c*(1-.8*ft*(np.abs(x-fx(z)+n*.5)<.16))[...,None];return np.where((z>hx(x)-.35-n*.4)[...,None],lin((84,60,40))*(.6+.8*fbm(x,z,4))[...,None],c)
    wall(s,-46,46,hx,-24,st);cut(s);return s
def karst(v,**k):
    s=Scene(el=46,az=-158,**k);X,Y=s.grid(-72,72,0,96,1500,1100);n=fbm(X*.09,Y*.09,6)-.5;g=float(sm(.02,.72,v));co=float(sm(.78,.98,v));h=.8+n*2+fbm(X*.9,Y*.9,5)*.14+rid(X*.03,Y*.03,7)*8*sm(50,88,Y);rs=np.hypot(X+.5,(Y-2.2)*1.0)+n*2.6
    for a,b,r in((17,16,4.6),(-19,24,5.2),(7,34,4.)):h=h-1.7*np.exp(-(np.hypot(X-a,Y-b)/r)**2)
    h=h-co*5.6*sm(5.3,4.1,rs);sl,_,_=s.slope(h);col=green(X,Y,(92,118,52),(128,134,72));col=bl(col,rock(X,Y,h,0,(206,198,178),(150,142,124)),np.maximum(sm(.9,1.5,sl),sm(.60,.68,fbm(X*.5,Y*.5,5))*.7));col=bl(col,lin((112,80,54)),sm(5.6,4.6,rs)*co);s.land(h,col,fine=3.2,bump=1.4);P=[(-6.8,3.2),(-10.,6.),(8.,3.6),(12.,7.),(-15,3.4),(19,5),(-21,9),(3.5,12)];Q=[(a,b,h[int(b/96*1099),int((a+72)/144*1499)]) for a,b in P];s.scatter(houses(),Q,np.full(len(Q),1.5),seed=2);dd=cKDTree(np.array(P)).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);s.forest(h,(sm(.46,.60,fbm(X*.13+3,Y*.13+8,5))+.04)*(sl<.8)*(dd>2.2)*(rs>6.4),30000,1.15,kinds=(0,1),seed=4);hx=lambda x:np.interp(x,X[0],h[0]);CV=[(-.5,-7.2,8.2,4.1),(15.8,-10.,7.4,3.7),(-16.8,-9.2,7.6,3.9),(7.6,-9.6,5.6,1.2),(-8.8,-9.,5.2,1.2)]
    def cave(x,z):
        d=np.full(x.shape,9.);sp=(1-np.abs(((x*1.15+.3*np.sin(x*3))%1)-.5)*2)**3*(.35+.65*vn(x*1.15,x*0+3))
        for a,b,w,q in CV:
            up=np.where(z>b,sp*.55,0);d=np.minimum(d,np.hypot((x-a)/(w*g+.05),(z-b)/(q*g+.05))+up*.9+ (fbm(x*.45,z*.45,5)-.5)*.5)
        if co>0:
            f=(np.abs(x+.5)<4.4+.0*z)&(z>-7);d=np.where(f,np.minimum(d,mix(9,.6,co)),d)
        return d
    fl=-7.7
    def push(x,z):return sm(1.02,.80,cave(x,z))*(5.5 if g>.04 else 0)*np.where((co>.4)&(np.abs(x+.5)<4.6)&(z>-4.4),.25,1)
    def st(x,z,n):
        c=layers(z,n*.4,((222,214,194),(204,194,172),(232,226,208),(190,180,160)),1.25);j=np.abs(((x*.21+.05*np.sin(z*1.1)+.35*vn(x*.1,np.floor(z/2.5)))%1)-.5)*4;c=c*.84*(1-.55*(j<.05+.08*g))[...,None];c=np.where((z>hx(x)-.9-n)[...,None],lin((112,78,52))*(.6+.8*fbm(x,z,4))[...,None],c);d=cave(x,z);i=sm(1.04,.92,d) if g>.04 else 0*d;c=bl(c,lin((168,148,116))*(.55+.7*fbm(x*.9,z*.9,5))[...,None],i);wl=np.maximum(fl-.0*z,-99);pool=(d<.98)&(z<-10.4)&(v>.28);c=np.where(pool[...,None],lin((24,96,112)),c);rb=(co>.3)&(np.abs(x+.5)<5.6-(z+11)*1.)&(z<-6.6)&(d<1);return np.where(rb[...,None],lin((150,122,92))*(.4+1.1*fbm(x*1.6,z*1.6,5))[...,None],c)
    wall(s,-46,46,hx,-24,st,push=push,nx=1700,nz=700,rough=lambda x,z:np.where((cave(x,z)<.98)&(z<-10.4),.12,.9));s.cam((0,-50,15),(0,0,-3.2),46);return s
def hurricane(v,**k):
    s=Scene(el=30,az=-50,clouds=0,**k);X,Y=s.grid(-62,62,-62,62,1500,1500);r=np.hypot(X,Y)+1e-3;a=np.arctan2(Y,X);ty=mix(1.9,2.9,v);th=ty*np.log(r+2.2);u,w=r*np.cos(a+th),r*np.sin(a+th);re=mix(4.2,2.5,v);big=fbm(u*.075+4,w*.075+9,6);mid=fbm(u*.26+1,w*.26+3,6);fine=fbm(X*.9+u*.3,Y*.9+w*.3,6)
    arm=.5+.5*np.cos(2*(a+th)+(big-.5)*5);core=mix(9,17,v);env=np.exp(-(r/core)**2.6)*mix(.55,1.05,v)+np.exp(-(r/mix(27,36,v))**4)*(arm**1.5)*mix(.75,.95,v);dn=env*(.55+.9*big)+(mid-.5)*.75*env+(mid-.52)*.45*np.exp(-(r/50)**4)+ (fine-.5)*.26*np.clip(env*2,.25,1);eye=sm(re*.75,re*1.25,r+(mid-.5)*mix(3,.6,v))
    es=float(sm(.18,.5,v));dn=dn*mix(1,eye,es);out=sm(.60,.80,fbm(X*.16+20,Y*.16,6))*.45*sm(22,46,r);dn=np.maximum(dn,out*(.6+.8*fine));H=np.clip(dn,0,2)**.9*(3.4+1.6*fine)+es*1.8*np.exp(-((r-re*1.5)/1.3)**2)*np.clip(dn,0,1)+.5
    sea=np.zeros(X.shape);col=np.broadcast_to(lin((8,38,66)),X.shape+(3,))*(.8+.5*fbm(X*.05,Y*.05,4))[...,None];s.land(sea+fbm(X*.7,Y*.7,5)*.05,col,rough=np.full(X.shape,.35),fine=2.4,bump=.5);dd=np.clip(dn-.13,0,9)*1.5;s.water(H-dd,H,k=1.7,wave=0,rough=1.,col=np.broadcast_to(np.array([.93,.94,.95]),X.shape+(3,)));bpy.data.objects['water'].name='clouds';s.cam((0,-46,70),(0,-2.5,0),50);return s
S=dict(volcano=volcano,valley=valley,meander=meander,delta=delta,glacier=glacier,coast=coast,dunes=dunes,dam=dam,sealevel=sealevel,deforest=deforest,biomes=biomes,citygrow=citygrow,watercycle=watercycle,subduct=subduct,rift=rift,transform=transform,quake=quake,fold=fold,karst=karst,hurricane=hurricane)
MI=dict(subduct=(75,170),rift=(75,170),quake=(75,170),fold=(75,170),karst=(65,170),hurricane=(900,1000),transform=(40,130),citygrow=(40,140),watercycle=(40,140),meander=(40,130),delta=(45,130),deforest=(50,150),sealevel=(40,130),biomes=(16,110),dunes=(25,120),coast=(30,120))
