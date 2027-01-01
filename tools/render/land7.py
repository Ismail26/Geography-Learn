"""Places and last Water topics: real relief regions, lagoon city, flooding village, storm river, water-budget tanks. python land7.py W H SPP OUT scene:value ..."""
import sys
A7=sys.argv[1:];sys.argv=['x']
from land6 import *
from PIL import Image
ARG=A7;TG='/home/claude/dl/x_three-globe-2.45.7/package/example/img/'
# ---------- real relief ----------
REG=[(-62,-9,46,('Amazonas','Marañón','Ucayali','Solimões')),(84,28.5,34,('Ganges','Ganga')),(-98,39.5,44,('Mississippi',)),(31.5,14,44,('Nile','White Nile','Blue Nile','Abay','Victoria Nile','Albert Nile','Mountain Nile')),(17,46,27,('Danube',)),(141,-28,38,('Murray',))]
CR=((0,-66,70),(0,4,-3),46);YC=6
def relief(v,**k):
    i=round(v*5) if v<=1 else int(v);lo0,la0,wd,mn=REG[i];s=Scene(el=36,az=-78,clouds=0,sunk=2.0,**k);X,Y=s.grid(-80,80,-52,96,1700,1500);q=wd/92.;C=math.cos(math.radians(la0));LA=la0+(Y-YC)*q;LO=lo0+X*q/C
    def smp(f,o=3,ch=None):
        a=np.asarray(f if not isinstance(f,str) else Image.open(TG+f)).astype('f4');a=a if ch is None else a[...,ch];H,W=a.shape;return mc(a,[np.clip((90-LA)/180*H-.5,0,H-1),((LO+180)/360*W-.5)%W],order=o,mode='nearest')
    T=np.clip(smp('earth-topology.png'),0,255)/255.;w=smp('earth-water.png',1,0)/255.
    if i==0 and w[750,300]<.5:pass
    lw=np.asarray(Image.open(TG+'earth-water.png').convert('L')).astype('f4')/255;inv=lw[400,800]<.5;w=smp(lw*255,1)/255.;w=1-w if inv else w
    wt=sm(.4,.6,w+(fbm(X*1.1,Y*1.1,5)-.5)*.25);n=fbm(X*.5,Y*.5,7);r=rid(X*.33+i,Y*.33,8);h=T**.95*7.6;gy,gx=np.gradient(gf(T,4));rg=np.clip(np.hypot(gx,gy)*70,0,1);h=h+rg*(r-.35)*2.3+(n-.5)*.4*(1-wt)+T*(r-.4)*1.1
    P=[];main=[]
    for nm,rk,p in json.load(open('/home/claude/hd/riv.json')):
        a=np.array(p);px=((a[:,0]-lo0+180)%360-180)*C/q;py=(a[:,1]-la0)/q+YC
        if (np.abs(px)<84).any() and ((py>-56)&(py<100)).any() and rk<=5:
            m=nm in mn;t=np.linspace(0,1,max(2,int(np.hypot(np.diff(px),np.diff(py)).sum()*5)+2));sg=np.concatenate([[0],np.cumsum(np.hypot(np.diff(px),np.diff(py)))]);sg/=max(sg[-1],1e-6);P.append(np.stack([np.interp(t,sg,px),np.interp(t,sg,py),np.full(len(t),.46 if m else .13+.05*(5-rk))],1));
            if m:main.append(np.stack([px,py],1).tolist())
    P=np.concatenate(P);d,ix=cKDTree(P[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1));d=d.reshape(X.shape)+(fbm(X*1.7,Y*1.7,3)-.5)*.18;rw=P[ix,2].reshape(X.shape);rv=sm(rw*1.15,rw*.8,d)*(1-wt);h=h-1.1*np.exp(-(d/(rw*3+.5))**2)*np.clip(h,0,1)*(1-wt);h=np.maximum(h,.12)*(1-wt)
    E=np.asarray(Image.open(TG+'earth-blue-marble.jpg').convert('RGB'));col=np.stack([smp(E[...,c]) for c in range(3)],-1);col=lin(np.clip(col,0,255));lu=col.mean(-1,keepdims=True);col=np.clip(lu+(col-lu)*1.25,0,1)*2.0*(.72+.55*n[...,None]);sl,_,_=s.slope(h);col=bl(col,rock(X,Y,h,0,(150,134,116),(104,94,86)),sm(.7,1.5,sl)*.5*(1-wt));col=bl(col,np.array([.84,.88,.93]),sm(5.0,6.2,h+(n-.5)*1.6+abs(LA)*.030)*sm(2.6,1.4,sl))
    sea=lin((18,84,134))*(.8+.5*fbm(X*.08,Y*.08,5)[...,None]);sea=bl(sea,lin((66,150,170)),sm(.30,.0,1-gf(1-wt,9))*0+sm(.02,.35,gf(1-wt,7))*.8);col=bl(col,sea,wt);col=bl(col,lin((40,140,226)),rv);s.land(h,col,rough=np.where(wt>.5,.34,np.where(rv>.5,.3,.92)),fine=2.2,bump=.7)
    s.cam(*CR);s.RK=dict(mist=(80,260),hazemax=.10,ex=.50);D=dict(main=main,cos=C,q=q,lo=lo0,la=la0)
    hz=lambda x,y:float(h[int(np.clip((y+52)/148*1499,0,1499)),int(np.clip((x+80)/160*1699,0,1699))]);L={}
    for a,b,nm in[((-20,-68),(-3.5,-58),0),((28.5,85),(25.4,84),1),((42,-110),(35,-90.5),2),((10,39),(20,31.5),3),((46.5,9.5),(44.5,24),4),((-31,151),(-34.6,142.5),5)]:
        if nm==i:D['pts']=[[ (p[1]-lo0)*C/q,(p[0]-la0)/q+YC] for p in(a,b)];D['pts']=[p+[hz(*p)] for p in D['pts']]
    D['main']=[[[x,y,hz(x,y)+.15] for x,y in p] for p in main];s.js=D;return s
# ---------- palms and lagoon city ----------
def palm(name,seed):
    r=np.random.default_rng(seed);V=[];F=[];M=[];cx=lambda t:.10*t*t
    for i in range(7):
        t=i/6
        for a in range(6):V.append((cx(t)+.022*(1.3-.5*t)*math.cos(a*1.047),.022*(1.3-.5*t)*math.sin(a*1.047),t*.8))
    for i in range(6):
        for a in range(6):F.append((i*6+a,i*6+(a+1)%6,i*6+6+(a+1)%6,i*6+6+a));M.append(0)
    for j in range(17):
        an=j*2.4+r.uniform(-.2,.2);up=r.uniform(-.1,.75);L=r.uniform(.30,.42);d=np.array([math.cos(an),math.sin(an)]);p=np.array([-d[1],d[0]]);b=len(V)
        for i in range(7):
            t=i/6;q=np.array([cx(1),0])+d*L*t;z=.8+L*(up*t-1.05*t*t);w=.075*math.sin(math.pi*min(1,t*.86+.14))
            V+=[(*(q-p*w),z-.045),(*q,z),(*(q+p*w),z-.045)]
        for i in range(6):F+=[(b+i*3,b+i*3+1,b+i*3+4,b+i*3+3),(b+i*3+1,b+i*3+2,b+i*3+5,b+i*3+4)];M+=[1,1]
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(float(c) for c in v) for v in V],[],F)
    for c in((120,98,72),(66,110,40)):m=bpy.data.materials.new(name);b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=.6;me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(M,'i4'));me.update();return me
CL=((0,-36,21),(1,34,2.0),50)
def lagos(v,**k):
    s=Scene(el=50,az=-118,clouds=.55,sunk=1.75,**k);X,Y=s.grid(-110,110,-32,240,1500,1700);n=(fbm(X*.07,Y*.07,6)-.5)*2
    f1=-(Y-9-3*np.sin(X*.07)-n*3+np.clip(X-2,0,60)*.75);f2=(-(X+27+6*np.sin(Y*.06)+n*3))-99*(Y<21);f3=(1-np.hypot((X-33)/27,(Y-47)/17))*17+n*2;f4=Y-92-6*np.sin(X*.04)-n*5;L=np.maximum.reduce([f1,f2,f3,np.minimum(f4,176-Y+4*np.sin(X*.05))]);h=np.where(L>0,.45+np.clip(L,0,6)*.13,np.maximum(-3,L*.22))+fbm(X*.8,Y*.8,4)*.12
    u=(np.floor(X/6.5+np.floor(Y/4.6)*.41)*7+np.floor(Y/4.6)*3)%5;F=np.stack([lin(c) for c in((104,134,58),(150,146,78),(86,116,48),(150,112,76),(122,142,70))])[u.astype(int)%5]*(.7+.6*fbm(X*.9,Y*.9,5)[...,None])*(1+.12*np.sin(X*5+u))[...,None];col=green(X,Y,(78,108,46),(116,126,62));farm=(f1>2.2)*(X<-3-Y*.1);col=np.where(farm[...,None],F,col);isl=f3>0;main_=(f2>1)|((f4>1)&(Y<172));gx=(np.abs((X/5.2)%1-.5)>.46)|(np.abs((Y/5.2)%1-.5)>.46);col=np.where((isl|main_)[...,None],lin((168,146,118))*(.75+.5*fbm(X,Y,4)[...,None]),col);col=np.where(((isl|main_)&gx)[...,None],lin((108,106,104)),col);col=bl(col,lin((222,204,160)),np.maximum(sm(1.1,.3,h),sm(168,172,Y)*(L>0)));s.land(h,col,fine=3,bump=.9)
    s.water(h,.05,deep=(26,86,98),shal=(96,140,122),k=.8,wave=.4,ws=.9);r=np.random.default_rng(8);G=lambda a,b:float(h[int((b+32)/272*1699),int((a+110)/220*1499)]);A=[];T=[];TH=[]
    for i in range(-21,21):
        for j in range(-5,36):
            for a in(-1.5,0,1.5):
                for b in(-1.4,1.4):
                    x=(i+.5)*5.2+a+r.uniform(-.2,.2);y=(j+.5)*5.2+b+r.uniform(-.2,.2)
                    if abs(x)>108 or y<-30 or y>168:continue
                    jj=int((y+32)/272*1699);ii=int((x+110)/220*1499)
                    if f3[jj,ii]>1.4:
                        hh=math.exp(-math.hypot(x-29,y-45)/11)*8.5*(.35+r.random())
                        if hh>1.3 and a!=0:T.append((x,y,G(x,y)));TH.append(hh)
                        elif r.random()<.8:A.append((x,y,G(x,y)))
                    elif main_[jj,ii] and L[jj,ii]>1.2 and r.random()<.86:
                        if r.random()<.02:T.append((x,y,G(x,y)));TH.append(r.uniform(1.4,3.4))
                        else:A.append((x,y,G(x,y)))
    B=[SC.bld('g1',1.9,1.4,.8,(226,212,184),(146,92,62)),SC.bld('g2',1.6,1.5,1.0,(214,188,150),(122,78,58)),SC.bld('g3',2.0,1.3,.75,(238,232,216),(150,150,150)),SC.bld('g4',1.6,1.4,1.5,(222,206,182))];s.scatter(B,A,np.full(len(A),.86),rot=np.where(r.random(len(A))<.4,1.5708,0.),seed=2);T=np.array(T);TH=np.array(TH);cl=np.digitize(TH,(2.,3.4,5.,7.))
    for q in range(5):
        w=cl==q
        if w.any():
            H=(1.6,2.7,4.2,6.,8.6)[q];s.scatter([SC.bld(f'tw{q}{z}',1.7-.15*z,1.5,H*(.88+.2*z),((226,220,208),(190,204,212),(206,176,150))[int(q+z*3)%3],fl=.34) for z in(0,1,2,.4,1.4)],T[w],np.ones(w.sum()),rot=np.zeros(w.sum()),seed=5+q)
    # long bridge over the lagoon
    BP=[(-34,34),(-20,37),(-6,38),(6,40),(17,45)]
    from scipy.interpolate import splprep,splev
    Q=np.stack(splev(np.linspace(0,1,64),splprep(np.array(BP,float).T,s=0,k=3)[0]),1);V=[];F_=[]
    for i,(a,b) in enumerate(Q):
        d=Q[min(63,i+1)]-Q[max(0,i-1)];d/=np.hypot(*d);p=np.array([-d[1],d[0]])*.75;z=1.0+1.0*math.sin(math.pi*i/63)**.5
        V+=[(a-p[0],b-p[1],z),(a+p[0],b+p[1],z),(a+p[0],b+p[1],z-.28),(a-p[0],b-p[1],z-.28)]
        if i%3==1:cyl(s,a,b,-3,z-.2,.22,(196,190,180),.8)
        if i:o=(i-1)*4;F_+=[(o,o+4,o+5,o+1),(o+1,o+5,o+6,o+2),(o+3,o+2,o+6,o+7),(o,o+3,o+7,o+4)]
    me=bpy.data.meshes.new('br');me.from_pydata([tuple(map(float,q)) for q in V],[],F_);m=bpy.data.materials.new('br');b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin((176,172,164)),1);me.materials.append(m);s.sc.collection.objects.link(bpy.data.objects.new('br',me))
    hb=[boat('c1',(150,110,70),cab=False),boat('c2',(200,60,48)),boat('c3',(238,236,228))]
    for i,(a,b,z) in enumerate(((-14,24,.4),(-6,20,2.2),(3,29,.2),(-16,46,1.1),(2,56,2.6),(-8,64,.3),(14,24,.8))):o=bpy.data.objects.new('bt',hb[i%3]);o.scale=(.62,)*3;o.location=(a,b,-.05);o.rotation_euler=(0,0,z);s.sc.collection.objects.link(o)
    pal=[palm(f'p{i}',i) for i in range(4)];N=9000;xx=r.uniform(-60,75,N);yy=r.uniform(-28,110,N);jj=((yy+32)/272*1699).astype(int);ii=((xx+110)/220*1499).astype(int);sh=(L[jj,ii]>.35)&((L[jj,ii]<2.4)|(r.random(N)<np.where(farm[jj,ii],.05,.10)))&(r.random(N)<.42);PP=np.array(A)[:,:2];dd=cKDTree(PP).query(np.stack([xx,yy],1))[0];K=sh&(dd>.9);s.scatter(pal,np.stack([xx,yy,h[jj,ii]],1)[K],r.uniform(1.7,3.,K.sum()),seed=4)
    d2=cKDTree(PP).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);mg=(f1>.2)*(X<14)*(X>-9-Y*.1)*(L>.2);s.forest(h,mg*.95*(d2>1)+(main_|isl)*.05*(d2>.9),70000,1.25,kinds=(0,1),seed=6);s.cam(*CL);s.RK=dict(mist=(60,320),hazemax=.34,ex=.24);return s
# ---------- flooding village ----------
def fterr():
    g=np.mgrid[0:1300,0:1200];X=g[1]/1199*110-55;Y=g[0]/1299*150-24;return X,Y
def flood(v,**k):
    lv=-.55+3.1*v+.8*v*v;s=Scene(el=36,az=-120,clouds=1.0,sunk=1.05,**k);X,Y=s.grid(-55,55,-24,126,1200,1300);n=(fbm(X*.07,Y*.07,6)-.5)*2;c=X+9-6*np.sin(Y*.055+.4);d=np.abs(c);h=np.where(c>0,.25+np.clip(d-4,0,99)*.098,.25+np.clip(d-4,0,99)*.06)+n*.8+fbm(X*.8,Y*.8,4)*.12+rid(X*.022,Y*.022,7)*13*sm(74,120,Y+np.abs(X)*.4);h=mix(h,-2.7,np.exp(-(d/4.1)**4))
    ry=np.abs(Y-14-1.2*np.sin(X*.1));rx=np.abs(X-13-1.5*np.sin(Y*.07));road=((ry<.75)&(c>3))|((rx<.75)&(Y>-24)&(Y<74));u=(np.floor(X/9+np.floor(Y/8)*.41)*7+np.floor(Y/8)*3)%5;F=np.stack([lin(q) for q in((120,140,66),(190,172,100),(100,126,58),(146,128,80),(142,156,84))])[u.astype(int)%5]*(.7+.6*fbm(X*.8,Y*.8,5)[...,None])*(1+.10*np.sin(X*4+u))[...,None];col=bl(green(X,Y,(84,112,50),(116,130,64)),F,((c<-3)|(X>34)|(Y>60))*1.);col=np.where(road[...,None],lin((150,138,120)),col);wet=sm(lv+.9,lv,h);col=col*(1-.35*wet[...,None]);s.land(h,col,rough=.93-.4*wet,fine=3,bump=1.)
    s.water(h,lv,deep=(84,78,58),shal=(132,120,88),k=1.3,wave=.30,ws=1.1,rough=.10);r=np.random.default_rng(4);P=[]
    for y in np.arange(-6,62,5.4):
        for x in(1.5,7.2,18.6,24.4,30):
            a,b=x+r.uniform(-.7,.7)+6*math.sin(y*.055+.4)*.35,y+r.uniform(-.8,.8);jj=int((b+24)/150*1299);ii=int((a+55)/110*1199)
            if ry[jj,ii]>2.2 and rx[jj,ii]>2.4 and c[jj,ii]>8.6 and r.random()<.9:P.append((a,b,h[jj,ii]))
    P=np.array(P);rot=np.where(r.random(len(P))<.5,1.5708,0);s.scatter([SC.bld('f1',1.7,1.15,.85,(232,224,208),(156,74,50)),SC.bld('f2',1.5,1.2,1.0,(214,196,170),(120,70,54)),SC.bld('f3',2.,1.15,.8,(240,238,230),(96,96,102))],P,np.full(len(P),2.05),rot=rot,seed=2);dd=cKDTree(P[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);edge=(np.minimum(np.abs((X/9+np.floor(Y/8)*.41)%1-.5),.5)>.48)|(np.abs((Y/8)%1-.5)>.48);bank=np.exp(-((d-6.4)/1.6)**2);den=(dd>2.6)*(~road)*(d>5)*(bank*.5+.10*(c>0)*(Y<60)+edge*.45*((c<-3)|(X>34))+sm(66,84,Y)*.8);s.forest(h,den,42000,2.3,kinds=(0,1,0,1,2),seed=4);s.cam((-13,-25,19),(5,17,0),50);s.RK=dict(mist=(50,220),hz=(176,188,196),hazemax=.5,ex=.30,sat=1.05)
    if v==0:
        gx=np.linspace(-34,38,160);gy=np.linspace(42,-3,100);GX,GY=np.meshgrid(gx,gy);jj=((GY+24)/150*1299).astype(int);ii=((GX+55)/110*1199).astype(int);hh=h[jj,ii];cc=np.where(road[jj,ii],3,0);rr=np.random.default_rng(1);cc=np.where((rr.random(cc.shape)<np.clip(den[jj,ii]*.9,0,.8))&(cc==0),1,cc)
        for (a,b,_),ro in zip(P,rot):w,e=(1.75,1.2) if ro==0 else (1.2,1.75);cc[(np.abs(GX-a)<w)&(np.abs(GY-b)<e)]=2
        s.js=dict(h=''.join('%02x'%int(np.clip((q+4)*22,0,255)) for q in hh.ravel()),c=''.join(str(int(q)) for q in cc.ravel()))
    return s
# ---------- storm river through a growing town ----------
QL=(.08,.36,.64,1.0)
def hydro(v,**k):
    K,J=int(v)//10,int(v)%10;lv=-1.75+2.9*QL[J];s=Scene(el=34,az=-112,clouds=1.0,sunk=1.0,**k);X,Y=s.grid(-80,80,-24,170,1300,1500);n=(fbm(X*.07,Y*.07,6)-.5)*2;c=X-(-5+13*np.sin(Y*.052-.5)+Y*.05);d=np.abs(c);h=.05+np.clip(d-4.4,0,99)**1.05*.055+n*.7*sm(5,12,d)+fbm(X*.8,Y*.8,4)*.12+rid(X*.02+2,Y*.02,7)*15*sm(80,140,Y+np.abs(X)*.4);h=mix(h,-2.6,np.exp(-(d/4.3)**4));E=(0,16,31,52)[K];C=np.hypot((X-14)*.9,(Y-30))+(fbm(X*.12,Y*.12,4)-.5)*7;inc=(C<E)&(d>6)
    gx=np.abs((X/5.)%1-.5)*5.;gy=np.abs((Y/5.)%1-.5)*5.;st=((gx<.36)|(gy<.36))&inc;u=(np.floor(X/9+np.floor(Y/8)*.41)*7+np.floor(Y/8)*3)%5;F=np.stack([lin(q) for q in((112,138,62),(166,160,90),(96,124,56),(130,132,72),(128,148,76))])[u.astype(int)%5]*(.7+.6*fbm(X*.8,Y*.8,5)[...,None]);col=bl(green(X,Y,(76,108,46),(108,126,60)),F,sm(.5,.56,fbm(X*.03+4,Y*.03,4))*(Y<90)*.8);col=np.where(inc[...,None],lin((158,154,146))*(.75+.4*fbm(X,Y,4)[...,None]),col);col=np.where(st[...,None],lin((84,84,86)),col);wet=sm(lv+.8,lv,h);col=col*(1-.35*wet[...,None]);s.land(h,col,rough=np.where(inc,.45,.92)-.3*wet,fine=3,bump=.9)
    s.water(h,lv,deep=(78,76,58),shal=(126,118,88),k=1.4,wave=.4+.25*QL[J],ws=1.2,rough=.10);r=np.random.default_rng(4);A=[];T=[];TH=[]
    for i in range(-15,15):
        for j in range(-4,22):
            for a in(-1.25,1.25):
                for b in(-1.25,1.25):
                    x,y=(i+.5)*5+a,(j+.5)*5+b;q=r.random(3);jj=int((y+24)/194*1499);ii=int((x+80)/160*1299)
                    if not(0<=jj<1500 and 0<=ii<1300) or not inc[jj,ii] or q[0]<.08 or d[jj,ii]<8:continue
                    hh=math.exp(-math.hypot(x-20,y-34)/(10+3*K))*(0,1.8,4.4,8.4)[K]*(.5+q[1])
                    if hh>1.1:T.append((x,y,h[jj,ii]));TH.append(hh)
                    else:A.append((x,y,h[jj,ii]))
    den=sm(.44,.56,fbm(X*.06+3,Y*.06+8,5))*.75+np.exp(-((d-6.8)/1.8)**2)*(.6,.45,.25,.10)[K]+sm(80,100,Y)*.5
    if A:s.scatter(SC.houses(),A,np.full(len(A),1.15),rot=np.where(r.random(len(A))<.4,1.5708,0.),seed=2)
    if T:
        T=np.array(T);cl=np.digitize(TH,(2.,3.6,5.6))
        for q in range(4):
            w=cl==q
            if w.any():H=(1.7,3.,4.8,7.)[q];s.scatter([SC.bld(f'h{q}{z}',1.9-.15*z,1.7,H*(.88+.2*z),((226,218,204),(196,204,210),(202,166,140))[(q+z)%3],fl=.36) for z in range(3)],T[w],np.ones(w.sum()),rot=np.zeros(w.sum()),seed=5+q)
    if A or len(T):dd=cKDTree(np.array(list(map(tuple,A))+list(map(tuple,T)))[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);den=np.where(inc,.05*(~st),den)*(dd>1.7)
    s.forest(h,den*(d>5.4)*np.where(Y<46,.10+.5*(np.abs(X)>30+Y*.3),1)*(np.hypot(X,Y+24)>12),60000,2.2,kinds=(0,1,0,2),seed=4);s.cam((-1,-23,10.5),(1,30,-7.),50);s.RK=dict(mist=(50,240),hz=(176,188,196),hazemax=.5,ex=.30,sat=1.05);return s
# ---------- water budget ----------
def wmat(name,kind):
    m=bpy.data.materials.new(name);t=nt(m);N=t.nodes;L=t.links;b=N['Principled BSDF'];co=N.new('ShaderNodeNewGeometry');bp=N.new('ShaderNodeBump');L.new(bp.outputs[0],b.inputs['Normal'])
    def ramp(src,a,c,p=.35,q=.65):r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].color=(*lin(a),1);e[1].color=(*lin(c),1);e[0].position=p;e[1].position=q;L.new(src,r.inputs[0]);return r.outputs[0]
    if kind in('sea','fresh','lake','river'):
        a,c={'sea':((6,60,100),(16,88,130)),'fresh':((60,190,220),(150,232,246)),'lake':((14,82,104),(52,150,158)),'river':((70,190,230),(160,236,250))}[kind];n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.55;n.inputs['Detail'].default_value=6;mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,1.6);L.new(co.outputs['Position'],mp.inputs[0]);L.new(mp.outputs[0],n.inputs[0]);L.new(ramp(n.outputs[0],a,c),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.05;b.inputs['Transmission Weight'].default_value=.25;n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=2.2;n2.inputs['Detail'].default_value=4;L.new(co.outputs['Position'],n2.inputs[0]);L.new(n2.outputs[0],bp.inputs['Height']);bp.inputs['Strength'].default_value=.18
    elif kind in('ice','frozen'):
        w=N.new('ShaderNodeTexVoronoi');w.inputs['Scale'].default_value=.62;w.feature='DISTANCE_TO_EDGE';L.new(co.outputs['Position'],w.inputs[0]);L.new(ramp(w.outputs[0],(178,216,234) if kind=='ice' else (150,160,162),(236,246,252) if kind=='ice' else (206,222,230),.0,.05),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.22;b.inputs['Subsurface Weight'].default_value=.3;L.new(w.outputs[0],bp.inputs['Height']);bp.inputs['Strength'].default_value=.6
        if kind=='frozen':
            n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.4;n.inputs['Detail'].default_value=9;L.new(co.outputs['Position'],n.inputs[0]);x=N.new('ShaderNodeMix');x.data_type='RGBA';r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.48;r.inputs[2].default_value=.58;L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],x.inputs[0]);L.new(b.inputs['Base Color'].links[0].from_socket,x.inputs[6]);x.inputs[7].default_value=(*lin((112,92,72)),1);L.new(x.outputs[2],b.inputs['Base Color'])
    else:
        w=N.new('ShaderNodeTexVoronoi');w.inputs['Scale'].default_value=5.2 if kind=='gravel' else 4.;L.new(co.outputs['Position'],w.inputs[0]);h=N.new('ShaderNodeHueSaturation');sp=N.new('ShaderNodeSeparateColor');L.new(w.outputs['Color'],sp.inputs[0]);L.new(ramp(sp.outputs[0],*(((70,82,92),(190,160,122)) if kind=='gravel' else ((46,70,30),(110,132,62))),.0,1.),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.18 if kind=='gravel' else .7;iv=N.new('ShaderNodeMath');iv.operation='MULTIPLY';iv.inputs[1].default_value=-1;L.new(w.outputs['Distance'],iv.inputs[0]);L.new(iv.outputs[0],bp.inputs['Height']);bp.inputs['Strength'].default_value=1.
    return m
TK=[[('sea',97.5),('fresh',2.5)],[('ice',68.7),('gravel',30.1),('fresh',1.2)],[('frozen',69.),('lake',20.9),('life',9.6),('river',.5)]]
CW=((0,-35.5,9.2),(0,0,2.0),50)
def budget(v,**k):
    i=round(v*3) if v<=1 else int(v)
    if i==3:
        s=Scene(el=30,az=-60,clouds=0,sunk=2.1,**k);t=s.sc.world.node_tree;t.nodes.clear();bg=t.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=(.004,.007,.014,1);bg.inputs[1].default_value=1;o=t.nodes.new('ShaderNodeOutputWorld');t.links.new(bg.outputs[0],o.inputs[0])
        bpy.ops.mesh.primitive_uv_sphere_add(radius=10,segments=256,ring_count=128);e=bpy.context.object;bpy.ops.object.shade_smooth();m=bpy.data.materials.new('dry');t=nt(m);N=t.nodes;L=t.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.1;co=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.vector_type='POINT';mp.inputs['Scale'].default_value=(1,-1,1);im=N.new('ShaderNodeTexEnvironment');im.image=bpy.data.images.load('/home/claude/hd/dry.png');L.new(co.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],im.inputs[0]);L.new(im.outputs[0],b.inputs['Base Color']);e.data.materials.append(m)
        la0,lo0=26,-92;e.rotation_euler=(0,0,0);D=lambda la,lo:np.array([math.cos(math.radians(la))*math.cos(math.radians(lo)),math.cos(math.radians(la))*math.sin(math.radians(lo)),math.sin(math.radians(la))]);cp=D(la0,lo0)*44
        for la,lo,R,c in((38,-104,1.086,(30,128,190)),(33.5,-86.5,.319,(70,190,226)),(32.6,-81.8,.055,(255,110,120))):
            p=D(la,lo)*(10+R*.96);bpy.ops.mesh.primitive_uv_sphere_add(radius=R,location=p,segments=64,ring_count=32);bpy.ops.object.shade_smooth();m=bpy.data.materials.new('w');b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=.04;b.inputs['Transmission Weight'].default_value=.35;b.inputs['IOR'].default_value=1.33;b.inputs['Emission Color'].default_value=(*lin(c),1);b.inputs['Emission Strength'].default_value=.18;bpy.context.object.data.materials.append(m)
        import mathutils
        for l in bpy.data.objects:
            if l.type=='LIGHT':l.rotation_euler=mathutils.Vector(D(48,-150)).to_track_quat('Z','Y').to_euler()
        rt=np.cross(-cp/44,[0,0,1]);rt/=np.linalg.norm(rt);s.cam(tuple(cp),tuple(rt*3.2),44);s.RK=dict(mist=(100,300),hazemax=0.,ex=.5);return s
    s=Scene(el=42,az=-140,clouds=.5,sunk=1.8,**k);X,Y=s.grid(-90,90,-34,220,900,1100);h=-.02+fbm(X*.12,Y*.12,5)*.5-.35+fbm(X*1.1,Y*1.1,4)*.06-np.clip(Y-20,0,60)*.05;h=np.where((np.abs(X)<16)&(np.abs(Y)<5),np.minimum(h,-.02),h);s.land(h,green(X,Y,(222,204,164),(206,184,140)),fine=5,bump=.7);s.water(h,-.7,deep=(10,76,112),shal=(94,176,172),k=.8,wave=.5,ws=.8,foam=np.exp(-((-.7-h-.05)/.10)**2)*.7)
    x=-13.;TH_=5.4
    for kd,p in TK[i]:
        w=max(.10,26*p/100);o=box3(s,x+w/2,0,TH_/2,max(.05,w-.10),4.6,TH_-.1,(255,255,255));o.data.materials.clear();o.data.materials.append(wmat(kd,kd))
        if kd=='life':r=np.random.default_rng(2);s.scatter([s.kinds()[0],s.kinds()[1]],[(x+r.uniform(.3,w-.3),r.uniform(-1.9,1.9),TH_-.1) for _ in range(16)],r.uniform(1.2,2.2,16),seed=3)
        if kd in('ice',):
            r=np.random.default_rng(3)
            for _ in range(26):a=r.uniform(.4,.9);q=box3(s,x+r.uniform(.7,w-.7),r.uniform(-1.7,1.7),TH_+a*.25,a,a,a,(255,255,255),rz=r.uniform(0,3));q.rotation_euler[0]=r.uniform(-.4,.4);q.data.materials.clear();q.data.materials.append(wmat('ice','ice'))
        x+=26*p/100
    for a in(-13.08,13.08):
        for b_ in(-2.42,2.42):box3(s,a,b_,2.85,.16,.16,5.9,(60,70,78),.4)
    for z in(.0,5.72):
        for b_ in(-2.42,2.42):box3(s,0,b_,z,26.3,.16,.16,(60,70,78),.4)
        for a in(-13.08,13.08):box3(s,a,0,z,.16,4.9,.16,(60,70,78),.4)
    box3(s,0,0,-.18,27.4,5.8,.30,(120,92,66));s.cam(*CW);s.RK=dict(mist=(60,260),hazemax=.4,ex=.12);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(fn,**getattr(q,'RK',{}))
            if hasattr(q,'js'):json.dump(q.js,open(fn+'.json','w'))
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
