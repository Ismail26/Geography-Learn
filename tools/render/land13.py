"""Radar depth, InSAR volcano, one tree for a lidar pulse, and leaning towers seen from straight above. python land13.py W H SPP OUT scene:value ..."""
import sys,base64
A13=sys.argv[1:];sys.argv=['x']
from land10 import *
ARG=A13
def canopy(v,**k):
    s=Scene(el=40,az=-140,clouds=.5,sunk=1.8,**k);X,Y=s.grid(-70,70,0,150,1400,1200);q=(fbm(X*.06,Y*.06,6)-.5)*2;h=q*.35*sm(0,6,Y)+fbm(X*.8,Y*.8,5)*.14+rid(X*.018+2,Y*.018,7)*16*sm(80,140,Y);s.land(h,green(X,Y,(72,94,42),(92,108,52)),fine=4,bump=1.2);r=np.random.default_rng(6);P=[]
    for x in(-19.5,-9.6,.2,10.,19.8):P.append((x+r.uniform(-.3,.3),2.2,13.+r.uniform(-.6,.6)))
    G=lambda a,b:float(h[int(b/150*1199),int((a+70)/140*1399)]);K=s.kinds();s.scatter([K[0],K[1],K[2]],[(a,b,G(a,b)-.1) for a,b,_ in P],np.array([c for *_,c in P]),idx=np.array([0,1,2,0,1]),seed=3);s.forest(h,((Y>7)&(Y<70))*.8,900,12.5,kinds=(0,1,2,3),seed=9)
    tp=lambda x:np.interp(x,X[0],h[0])
    def st(x,z,n):
        g=vn(x*3,z*3.4)*.5+vn(x*7,z*8)*.5;f=fbm(x*.7,z*.7,6);d=tp(x)-z;a=lin((62,42,28))*(.5+.6*f+.5*g)[...,None];b=lin((122,82,52))*(.5+.6*f+.4*g)[...,None];c=lin((150,122,90))*(.5+.6*f+.5*g)[...,None];o=bl(a,b,sm(1.1,1.8,d+f*.8-.4));o=bl(o,c,sm(4.2,5.6,d+f*1.4-.7));return o*1.2
    SC.wall(s,-46,46,tp,-12,st,bump=1.3,dim=.72)
    def root(x,z,a,l,w,dp=0):
        P=[(x,-.12,z)];n=int(l/.5)
        for i in range(n):a+=r.normal(0,.22)-(a+math.pi/2)*.04;x+=math.cos(a)*.5;z+=math.sin(a)*.5;P.append((x,-.12,z));(r.random()<.30 and dp<2 and l>2) and root(x,z,a+r.choice([-1,1])*r.uniform(.5,1.1),l*(1-i/n)*.6,w*(1-i/n)*.6,dp+1)
        if len(P)>2:tube(s,P,w,w*.2,(150,112,78))
    for i in range(70):
        z=r.uniform(-10.5,-1.6);boulder(s,r.uniform(-30,30),.05,z,r.uniform(.14,.55)*(1+.5*(z<-6)),(168,152,132),i,.75)
    for a,_,_ in P:
        for t in(-2.6,-2.1,-1.57,-1.05,-.6):root(a,float(tp(np.array(a)))-.1,t,r.uniform(3,5.4),.16)
    s.cam((0,-37,7.4),(0,0,4.4),50);s.RK=dict(mist=(40,170),hazemax=.45,ex=.36);return s
CVO=((0,-66,44),(0,0,3.5),50)
def volc(v,**k):
    s=Scene(el=36,az=-122,clouds=.3,sunk=1.8,**k);X,Y=s.grid(-110,110,-48,220,2000,2200);q=(fbm(X*.04,Y*.04,6)-.5)*2;R=np.hypot(X,Y*1.04);a=np.arctan2(Y,X);gu=rid(a*3.2+2,R*.02,5);H0=15*np.exp(-(R/19)**1.35)-5.2*np.exp(-(R/3.6)**4)+q*1.2*sm(10,40,R);h=H0+(gu-.42)*3.4*sm(3.5,9,R)*sm(40,16,R)+(rid(X*.12,Y*.12,7)-.4)*1.1*sm(2,8,R)*sm(46,20,R)+fbm(X*.8,Y*.8,4)*.12+rid(X*.012+1,Y*.012,7)*22*sm(110,190,Y);sl,_,_=s.slope(h);z=h+q;col=green(X,Y,(72,104,42),(108,126,58));col=bl(col,lin((112,92,76))*(.6+.7*fbm(X*.6,Y*.6,6))[...,None],np.maximum(sm(6.5,9.5,z),sm(.9,1.4,sl)));col=bl(col,lin((70,58,54))*(.6+.7*fbm(X*.7,Y*.7,6))[...,None],sm(9.5,12,z));col=bl(col,lin((206,186,120)),sm(3.4,2.,R)*sm(.45,.6,fbm(X*.7,Y*.7,4))*.7);u=(np.floor(X/8+np.floor(Y/6)*.41)*7+np.floor(Y/6)*3)%5;F=np.stack([lin(c) for c in((118,146,64),(198,178,104),(98,130,56),(158,134,88),(148,162,84))])[u.astype(int)%5]*(.75+.5*fbm(X*.6,Y*.6,5)[...,None]);col=bl(col,F,sm(30,34,R+q*4)*(Y<100)*(z<2.4));s.land(h,col,fine=3,bump=1.2);s.forest(h,sm(.42,.52,fbm(X*.05+3,Y*.05,5))*sm(7.5,5.5,z)*(sl<1.)*(1-.9*sm(30,34,R+q*4)*(Y<100)),120000,1.7,kinds=(0,1,0,2),seed=4);r=np.random.default_rng(3);G=lookup(h,s.g);A=[]
    for cx,cy in((34,-12),(-36,8),(28,22),(-26,-24)):
        for _ in range(46):x,y=cx+r.normal(0,3),cy+r.normal(0,2.4);(abs(float(G(x,y)))<4 and all(math.hypot(x-p[0],y-p[1])>1.2 for p in A)) and A.append((x,y,float(G(x,y))))
    s.scatter(SC.houses(),A,np.full(len(A),.75),seed=2);gx=(np.arange(160)+.5)/160*100-50;gy=31.25-(np.arange(100)+.5)/100*62.5;XX,YY=np.meshgrid(gx,gy);hh=np.clip(G(XX,YY)+1.5,0,18);s.js=dict(h=base64.b64encode((hh/18*65535).astype('<u2').tobytes()).decode());s.cam(*CVO);s.RK=dict(mist=(70,300),hazemax=.42,ex=.36);return s
def onetree(v,**k):
    s=Scene(el=34,az=-118,clouds=.6,sunk=1.8,**k);X,Y=s.grid(-70,70,-22,170,1300,1700);q=(fbm(X*.05,Y*.05,6)-.5)*2;h=q*.5*sm(2,20,Y)+fbm(X*.9,Y*.9,5)*.12+rid(X*.016+2,Y*.016,7)*18*sm(90,160,Y);s.land(h,green(X,Y,(86,116,48),(120,134,62)),fine=4,bump=1.2);G=lookup(h,s.g);s.scatter([s.kinds()[0]],[(-7.6,0,float(G(-7.6,0))-.1)],np.array([13.6]),rot=np.array([1.1]),seed=1);s.forest(h,sm(.42,.5,fbm(X*.05+3,Y*.05,5))*(Y>46)*(Y<130),9000,9.,kinds=(0,1,2,3),seed=5);r=np.random.default_rng(4);T=[tuft(f'ot{i}',c,9,1.,.028,.45,i) for i,c in enumerate((((104,140,52),(132,156,66)),((92,128,46),(150,154,74))))];x=r.uniform(-20,20,9000);y=r.uniform(-16,34,9000);s.scatter(T,np.stack([x,y,G(x,y)],1),r.uniform(.25,.6,9000),seed=2);s.cam((0,-31,7.),(0,0,7.),50);s.RK=dict(mist=(40,190),hazemax=.42,ex=.36);return s
LH=60.;LT=(24.,9.)
def lean(v,**k):
    s=Scene(el=50,az=-135,clouds=0,sunk=1.8,**k);X,Y=s.grid(-46,46,-30,30,1700,1150);B=8.;gx=np.abs((X+4)/B%1-.5)*B;gy=np.abs((Y+3.5)/B%1-.5)*B;ed=lambda g:B/2-g;dx,dy=ed(np.abs(((X)/B+.5)%1-.5)*B),ed(np.abs(((Y-1.)/B+.5)%1-.5)*B);rx=np.abs((X/B+.5)%1-.5)*B;ry=np.abs(((Y-1.)/B+.5)%1-.5)*B;road=(rx>B/2-1.05)|(ry>B/2-1.05);walk=((rx>B/2-1.45)|(ry>B/2-1.45))&~road;park=(np.floor(X/B+.5)==-2)&(np.floor((Y-1.)/B+.5)==1);col=np.where(road[...,None],lin((92,94,98)),lin((168,162,150))*(.85+.3*fbm(X,Y,5)[...,None]));col=np.where(walk[...,None],lin((196,192,184)),col);col=np.where((park&~road&~walk)[...,None],green(X,Y,(84,118,50),(110,134,62)),col);ln=((np.abs(rx-B/2)<.06)&((Y/1.6)%1<.5)|(np.abs(ry-B/2)<.06)&((X/1.6)%1<.5));col=np.where(ln[...,None],lin((236,232,214)),col);h=np.zeros(X.shape)+fbm(X*2,Y*2,3)*.02;s.land(h,col,fine=6,bump=.4);r=np.random.default_rng(12);n=0
    for i in range(-5,6):
        for j in range(-4,4):
            if i==-2 and j==1:continue
            for a in(-1.,1.):
                for b in(-1.,1.):
                    x,y=i*B+a*1.28,j*B+1.+b*1.28;w,d=r.uniform(1.9,2.35),r.uniform(1.9,2.35);H=r.uniform(2.5,8.5)*(1.25-.5*min(1,math.hypot(x-4,y)/30));tg=abs(x-(LT[0]+1.28))<.1 and abs(y-(LT[1]+1.28))<.1
                    c=((222,214,200),(188,200,210),(198,162,138),(236,232,224),(164,150,138))[r.integers(5)]
                    if tg:H,c,w,d=14.,(226,120,84),2.3,2.3
                    hh=max(.12,H*v);s.scatter([(SC.bld0 if tg else SC.bld)(f'l{n}',w,d,hh,c,(c if 0 else None),fl=.62)],[(x,y,0)],np.array([1.]),rot=np.array([0.]),seed=1);n+=1
    T=[(x,y,0) for x,y in zip(r.uniform(-19.3,-12.7,60),r.uniform(5.7,12.3,60))]+[(i*B+4.+sg*1.25,y,0) for i in range(-5,5) for y in np.arange(-24,26,2.1) for sg in(-1,1) if abs((y-1)/B%1-.5)>.16];s.scatter([s.kinds()[0],s.kinds()[1]],T,r.uniform(.8,1.25,len(T)),seed=2);s.cam((0,0,LH),(0,.01,0),2*math.degrees(math.atan(36/LH)));s.sc.camera.rotation_euler=(0,0,0);s.RK=dict(mist=(900,1000),hazemax=0,ex=.42);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP)
            if hasattr(q,'js'):json.dump(q.js,open(fn+'.json','w'))
            q.render(fn,**getattr(q,'RK',{}));print('ok',a,flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
