"""The lake behind a dam cut open: brown water comes in, slows, mud sinks; clearer water leaves."""
from dam21 import *
LV,TL,XD,TP=5.5,-2.0,3.4,7.6
def bed(x):return np.interp(x,[-60,-24,-8,XD,7,12,60],[6.,3.2,-.9,-4.2,-4.6,-4.1,-5.2])+.0
def mudt(x,v):return bed(x)+v*3.0*sm(-25,-12,x)*mix(1.,.72,sm(-9,XD,x))*(x<XD+.01)
def face(s,x,tp,bt,col,y=0.,rough=.9,bump=1.,fine=2.6,em=0.,nz=260,keep=None):
    t=np.linspace(0,1,nz)[:,None];T=tp[None];B=bt[None];Z=T+(B-T)*t;XX=np.broadcast_to(x,Z.shape).copy();C=col(XX,Z);q=(s.X,s.Y);s.X,s.Y=XX,np.full(Z.shape,y);s.land(Z,C,rough=np.full(Z.shape,rough),emis=C*em if em else None,fine=fine,bump=bump);s.X,s.Y=q
def dprof(z):return XD+1.5+np.clip(TP-1.2-z,0,None)**1.06*.40       # downstream side of the dam
def scene(v,**k):
    s=Scene(el=44,az=-155,**k);X,Y=s.grid(-46,46,0,80,1300,1100);n=fbm(X*.10,Y*.10,6)-.5;b=mudt(X,v);yb=np.interp(X,[-46,-20,0,XD,9,46],[7,9,10,10,4.5,5]);h=np.maximum(b*(Y<16)-99*(Y>=16),bed(X)+(np.clip(Y+n*5-yb,0,None)/9)**1.35*6.5+fbm(X*.8,Y*.8,5)*.25*sm(1,5,Y)+rid(X*.03+1,Y*.03,7)*22*sm(28,75,Y));h=erode(h,s.cell,12);sl,_,_=s.slope(h);up=X<XD+.6
    col=green(X,Y);col=bl(col,rock(X,Y,h,.7),sm(.85,1.4,sl+n*.4));col=bl(col,lin((176,156,122)),up*sm(LV+.8,LV+.2,h)*.9);col=bl(col,lin((110,76,46)),up*(h<LV-.3)*.8);col=bl(col,lin((140,128,104)),(~up)*sm(TL+.9,TL+.2,h)*.8);s.land(h,col,fine=3.,bump=1.3)
    mw=np.clip(sm(2,-17,X+(fbm(X*.18,Y*.22,5)-.5)*11),0,1)[...,None];cs=lin((40,104,118))*(1-mw)+lin((146,104,62))*mw;s.water(np.where(X<XD,h,60),LV,k=1.6,wave=.3,ws=1.2,col=cs)
    fm=np.clip(sm(.50,.72,fbm(X*1.6,Y*1.6,6)+.34*np.exp(-np.hypot((X-10)*.45,Y*.5)/1.5))*sm(20,9.5,X),0,1);s.water(np.where(X>7,h,60),TL,k=1.9,wave=.4,ws=1.6,foam=fm,deep=(18,86,112),shal=(74,156,168))
    # the cut faces: rock, mud, water
    x=np.linspace(-34,34,1700);bd=bed(x);mt=mudt(x,v)
    def rk(a,z):
        c=layers(z,(fbm(a*.5,z*.5+9,6)-.5)*.5,STR,1.5)*.9;return bl(c,lin((96,80,62)),sm(1.0,.0,bed(a)-z)*.6)*(.8)
    wall(s,-34,34,lambda q:bed(q),-22,lambda a,z,m:rk(a,z),dim=.62)
    if v>.01:
        q=x[x<=XD]
        def md(a,z):
            f=(z-bed(a))/1.0;n=fbm(a*.25,z*1.2,5);i=np.floor((f+n*.35)/.34);g=.78+.5*vn(i*5.1,i*0+2);e=np.abs((f+n*.35)/.34-i-.5)*2;return lin((84,56,34))*(g*(1-.35*sm(.8,1,e))*(.7+.6*fbm(a*2.4,z*4,5)))[...,None]
        face(s,q,mudt(q,v),bed(q)-.03,md,y=-.06,bump=1.6,nz=200,em=.03)
    def wt(a,z):
        d=(LV-z)/10;m=sm(1.5,-15,a+(fbm(a*.22,z*.35,6)-.5)*13-(d*3.4));m=np.maximum(m,sm(1.5,.1,z-mudt(a,v)+(fbm(a*.5,z*.6,5)-.5)*1.2)*.75*sm(XD,-2,a));c=bl(np.ones(a.shape+(3,))*lin((34,104,122)),lin((8,48,68)),d*1.1);return bl(c,lin((88,54,26))*(.72+.56*fbm(a*.5,z*.9,6))[...,None],np.clip(m,0,1)*.93)
    q=x[x<=XD];face(s,q,np.full(q.shape,LV),np.minimum(mudt(q,v)-.02,LV-.001),wt,y=-.03,rough=.22,bump=.12,fine=.9,em=.16)
    q=x[x>=6.6]
    def wd(a,z):f=np.clip(np.exp(-np.hypot((a-10.2)*.5,(z-TL+.5)*.9)/1.0)*1.7*fbm(a*1.7,z*1.9,6)*1.3,0,.95);c=bl(np.ones(a.shape+(3,))*lin((40,122,142)),lin((12,68,92)),(TL-z)/2.6);return bl(c,np.array([.85,.91,.93]),f)
    face(s,q,np.full(q.shape,TL),bed(q)-.02,wd,y=-.03,rough=.22,bump=.12,fine=.9,em=.16)
    # the dam: cut face in front, body running back into the hill
    zs=np.linspace(-5.3,TP,420);u=np.linspace(0,1,340);U,Z=np.meshgrid(u,zs);A=XD+U*(dprof(Z)-XD);zt=-.35;tun=np.abs(Z-zt+ (A-XD)*.10);r_=.62;c=lin((192,187,174))*(.70+.5*fbm(A*1.6,Z*1.6,6))[...,None];c=c*(1-.30*np.exp(-(np.abs((Z/1.55)%1-.5)-.5)**2/.0006))[...,None]*(1-.0*U)[...,None];c=c*(.86+.24*(vn(A*16,Z*16)>.72))[...,None];c=bl(c,lin((96,98,98)),(tun<r_+.16)&(tun>=r_));w=(tun<r_);c=bl(c,lin((52,138,160))*(.8+.45*fbm(A*.8,(Z-zt+(A-XD)*.1)*5,5))[...,None],w*1.);Y_=np.where(w,-.68,-.76)
    def put(name,V,sh,c,ro,bu,em=0):
        o=surf(s,name,V.reshape(-1,3),quads(*sh),c.reshape(-1,3),ro,bu,5.)
    put('cutdam',np.stack([A,Y_,Z],-1),A.shape,c,.85,.03)
    YE=15.;yy=np.linspace(-.7,YE,500);zz=np.linspace(-5,TP-1.2,420);B,Zd=np.meshgrid(yy,zz);jt=np.exp(-((np.abs((B/2.3)%1-.5)-.5)*2.3/.05)**2);lf=np.exp(-((np.abs((Zd/.62)%1-.5)-.5)*.62/.03)**2);c=lin((196,190,176))*((.76+.45*fbm(B*.6,Zd*.5,6))*(1-.5*jt)*(1-.25*lf)*(1-.4*sm(.52,.72,fbm(B*2.4,Zd*.15,5))))[...,None];put('down',np.stack([dprof(Zd)-.06*jt,B,Zd],-1),B.shape,c,.88,.04)
    K=Kit();ax,ay=(1,0),(0,1);m=YE/2+.35
    K.box('conc',(XD+.06,m-.72),ax,ay,.06,m,-5,TP);K.box('asph',(XD+.75,m-.72),ax,ay,.80,m,TP-.1,TP+.03);K.box('conc',(XD+.75,m-.70),ax,ay,.73,m,TP-1.25,TP-.1)
    for a in(XD-.05,XD+1.56):K.box('pale',(a,m-.72),ax,ay,.08,m+.02,TP-.4,TP+.42)
    for i in range(6):K.tube('steel',[(XD+1.5,1.2+i*2.5,TP),(XD+1.5,1.2+i*2.5,TP+1.6),(XD+1.1,1.2+i*2.5,TP+1.7)],.035,6)
    K.box('pale',(XD-.55,2.6),ax,ay,.55,.75,-4,TP+.1);K.box('wall',(XD-.55,2.6),ax,ay,.5,.68,TP+.1,TP+1.5);K.box('roof',(XD-.55,2.6),ax,ay,.62,.8,TP+1.5,TP+1.68);K.box('glass',(XD-.55,1.915),ax,ay,.24,.01,TP+.5,TP+1.1)
    for y0,kc in((4.6,'1'),(9.,'2')):K.box('car'+kc,(XD+.95,y0),ax,ay,.19,.44,TP+.1,TP+.28);K.box('glass',(XD+.95,y0),ax,ay,.17,.26,TP+.28,TP+.43,.85,.75)
    K.out(s.sc,MATS(),smooth=('steel',))
    den=sm(1.1,.7,sl)*sm(.36,.52,fbm(X*.13+3,Y*.13+8,5))*(h>np.where(up,LV+.7,TL+.7))*((np.abs(X-6)>4)|(Y>17));s.forest(h,den,30000,1.7,kinds=(0,1,2,3),seed=4);s.cam((-1.,-50,14),(-1.,0,1.3),45);return s
if __name__=='__main__':
    O=sys.argv[1]+'/';W,H,sp=map(int,sys.argv[2:5]);os.makedirs(O,exist_ok=True)
    for a in sys.argv[5:]:t=time.time();s=scene(float(a),W=W,H=H,spp=sp);s.render(O+'silt_'+a,mist=(56,170),hz=(190,208,224),hazemax=.6)
