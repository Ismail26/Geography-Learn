"""Lake level, soil moisture, water colour, farmland from the air and the contour hills. python land8.py W H SPP OUT scene:value ..."""
import sys
A8=sys.argv[1:];sys.argv=['x']
from land7 import *
ARG=A8
def lake(v,**k):
    lv=(v*14-9)*.45;s=Scene(el=40,az=-118,clouds=.45,sunk=1.75,**k);X,Y=s.grid(-90,90,-28,200,1400,1600);n=(fbm(X*.05,Y*.05,6)-.5)*2;c=np.abs(X-6*np.sin(Y*.035)-2)
    w=30+8*np.sin(Y*.06+1)+n*9+sm(20,-20,Y)*10;h=-7.5+11.2*sm(-.62,.42,(c-w)/26)+np.clip(c-w-8,0,99)*.16+n*1.6*sm(10,40,c)+fbm(X*.8,Y*.8,5)*.16;h=np.maximum(h,mix(-7.5,6.5,np.exp(-(np.hypot((X+13)/9,(Y-46)/11))**2.4))+n*1.2);h=h+sm(118,160,Y)*(6+rid(X*.02,Y*.02,7)*22);near=sm(-4,-18,Y);h=mix(h,np.maximum(h,-5.6+near*7.4+n*.5),near)
    hr=h+n*.12;ring=sm(3.05,2.5,hr);st=.5+.5*np.sin(hr*9.);bare=lin((204,180,138))*(.72+.22*st+.35*fbm(X*.9,Y*.9,5))[...,None] if 0 else lin((204,180,138))*(.66+.20*st+.35*fbm(X*.9,Y*.9,5))[...,None];bare=bl(bare,lin((150,122,90)),sm(-2.,-6.,h)*.7);sl,_,_=s.slope(h);col=green(X,Y,(74,104,44),(108,122,58));col=bl(col,rock(X,Y,h),sm(.95,1.5,sl)*(1-ring));col=bl(col,bare,ring);wet=sm(lv+.45,lv,h);col=col*(1-.4*wet[...,None]);s.land(h,col,rough=.93-.45*wet,fine=3,bump=1.1)
    fo=np.exp(-((lv-h-.05)/.07)**2)*.35;s.water(h,lv,deep=(10,62,92),shal=(78,150,150),k=.55,wave=.45,ws=.9,foam=fo);s.forest(h,sm(3.0,3.5,hr)*sm(1.4,.8,sl)*sm(.32,.46,fbm(X*.06+3,Y*.06+8,5)),110000,2.6,kinds=(0,1,2,3),seed=4)
    gx,gy=-8.5,-2.;z0=float(h[int((gy+28)/228*1599),int((gx+90)/180*1399)]);[box3(s,gx,gy,-4.95+i*.9,.62,.22,.9,(236,236,232) if i%2 else (204,34,40)) for i in range(10)];cyl(s,gx,gy+.3,z0-1,4.3,.13,(90,94,98),.5,.5)
    hb=[boat('l1',(210,60,44)),boat('l2',(238,238,232),cab=False)]
    for a,b,z,i in((9,14,.5,0),(-3,30,2.4,1),(20,44,1.2,1)):
        g=float(h[int((b+28)/228*1599),int((a+90)/180*1399)]);o=bpy.data.objects.new('bt',hb[i]);o.scale=(1.15,)*3;o.location=(a,b,max(lv-.3,g-.03));o.rotation_euler=(0 if lv-.3>g else .28,0,z);s.sc.collection.objects.link(o)
    s.cam((0,-27,9.),(0,30,3.4),50);s.RK=dict(mist=(60,260),hazemax=.45,ex=.4);return s
def soil(v,**k):
    s=Scene(el=42,az=-125,clouds=.15+.95*v,sunk=1.9-.7*v,**k);X,Y=s.grid(-26,26,-10,70,1500,2200);n=(fbm(X*.12,Y*.12,6)-.5)*2;g=np.random.default_rng(3);q=np.arange(-28,28,.95);P=np.stack(np.meshgrid(q,np.arange(-11,40,.95)),-1).reshape(-1,2);P=P+g.uniform(-.42,.42,P.shape);wx=X+(fbm(X*1.3,Y*1.3,4)-.5)*.5;wy=Y+(fbm(X*1.3+9,Y*1.3,4)-.5)*.5;d,ix=cKDTree(P).query(np.stack([wx.ravel(),wy.ravel()],1),k=2);e=(d[:,1]-d[:,0]).reshape(X.shape);cell=g.random(len(P))[ix[:,0]].reshape(X.shape)
    dry=sm(.62,.05,v);cr=sm(.17,.03,e)*dry*sm(34,18,Y);h=n*.16+fbm(X*2.2,Y*2.2,5)*.10+(np.sin(Y*0+X*2.6)*.05*sm(.1,.5,v))-.34*cr+(1-cr)*dry*.05*np.minimum(e,.5)+rid(X*.03,Y*.03,6)*0;h=h+sm(44,70,Y)*.6
    soilc=(lin((198,158,112))*(1-v)**1.2+lin((88,56,36))*(1-(1-v)**1.2))*(.72+.4*fbm(X*1.1,Y*1.1,6)+.18*(cell-.5)*dry)[...,None];pud=.17*n+.10*fbm(X*2.2,Y*2.2,5);lv=mix(-.30,.035,sm(.55,1.,v));col=bl(soilc,lin((46,30,22)),cr*.85);gr=sm(36,44,Y);col=bl(col,green(X,Y,tuple(mix(np.array((168,150,92)),np.array((78,112,46)),v)),tuple(mix(np.array((186,164,104)),np.array((104,128,56)),v))),gr);s.land(h,col,rough=np.clip(.95-.62*v,0,1)+0*X,fine=6,bump=1.2)
    if v>.5 and (h[Y<40]<lv).any():s.water(np.where(Y<40,h,9),lv,deep=(96,82,64),shal=(120,100,78),k=6.,wave=.05,ws=2.,rough=.03)
    r=np.random.default_rng(5);T=[]
    for kk in range(3):
        V=[];F=[]
        for b in range(9):
            an=r.uniform(0,6.28);le=r.uniform(.6,1.);bend=.25+.75*(1-v);bx,by=math.cos(an)*.42*le,math.sin(an)*.42*le;w=.045;px,py=-math.sin(an)*w,math.cos(an)*w;i=len(V);V+=[(0,0,0),(bx*.45+px,by*.45+py,le*.55),(bx*.45-px,by*.45-py,le*.55),(bx*1.1,by*1.1,le*(1-.6*bend))];F+=[(i,i+1,i+2),(i+2,i+1,i+3)]
        me=bpy.data.meshes.new('sd');me.from_pydata(V,[],F);m=bpy.data.materials.new('sd');b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(tuple(mix(np.array((170,138,72)),np.array((74,132,42)),sm(.12,.55,v))*(.9+.1*kk))),1);b.inputs['Roughness'].default_value=.6;me.materials.append(m);T.append(me)
    pos=[(x+r.uniform(-.1,.1),y+r.uniform(-.1,.1)) for x in np.arange(-25,25,2.4) for y in np.arange(-6,36,.62) if r.random()<.86];Q=[(a,b,float(h[int((b+10)/80*2199),int((a+26)/52*1499)])) for a,b in pos];s.scatter(T,Q,r.uniform(.45,.85,len(Q))*mix(.62,1.15,sm(0,.6,v)),seed=3);s.forest(h,(Y>50)*(Y<69)*sm(.40,.55,fbm(X*.2+3,Y*.2,4)),6000,4.4,kinds=(0,1,1),seed=6);s.cam((0,-9.2,2.9),(0,20,1.6),50);s.RK=dict(mist=(30,110),hazemax=.35,ex=.45-.1*v);return s
def rivcol(v,**k):
    s=Scene(el=46,az=-120,clouds=.4,sunk=1.75,**k);X,Y=s.grid(-80,80,-26,190,1400,1600);n=(fbm(X*.06,Y*.06,6)-.5)*2;cx=-8+14*np.sin(Y*.034-.2);W=17+5*np.sin(Y*.05)+n*3;d=np.abs(X-cx)-W;h=np.where(d>0,.5+np.clip(d,0,99)*.06+n*.8*sm(2,12,d),np.maximum(-4.2,d*.42))+fbm(X*.8,Y*.8,5)*.13+rid(X*.02+1,Y*.02,7)*15*sm(100,160,Y);sl,_,_=s.slope(h);col=bl(green(X,Y,(76,110,46),(110,126,58)),lin((208,188,146)),sm(.8,.3,h));col=bl(col,rock(X,Y,h),sm(.95,1.5,sl)*(h>1));s.land(h,col,fine=3,bump=1.)
    K=[(8,74,104),(30,112,110),(116,128,62),(156,116,54),(166,110,50)];i=min(3,int(v*4));u=v*4-i;base=lin(K[i])*(1-u)+lin(K[i+1])*u;str_=fbm((X-cx)*.16+3,Y*.028+(fbm(X*.08,Y*.05,4)-.5)*2.4,6);cl=lin((10,72,102)) if v<.3 else lin((96,112,82));a=np.clip(1-sm(0,.35,(str_-.42))*0-(sm(.60,.40,str_))*.55*min(1,v*2.2),0,1)[...,None];wc=(base*a+cl*(1-a))*(.9+.25*str_[...,None])*(1-.42*min(1,v*1.6));D=np.clip(-h,0,9);bot=np.exp(-D*(.55+v*5))[...,None]*(1-v);wc=wc*(1-bot)+lin((150,176,132))*bot;s.water(h,0.,k=.9+6*v,wave=.35,ws=.9,col=wc,rough=.08,foam=np.exp(-((-h-.05)/.07)**2)*.4)
    s.forest(h,sm(1.1,1.6,h)*sm(1.4,.8,sl)*np.maximum(sm(.36,.5,fbm(X*.06+3,Y*.06+8,5)),np.exp(-((d-6)/4)**2)*.7),90000,2.4,kinds=(0,1,0,1,2),seed=4);hb=[boat('r1',(214,64,46)),boat('r2',(240,240,234))]
    for a,b,z,i in((-4,8,.7,0),(-13,44,1.9,1)):o=bpy.data.objects.new('bt',hb[i]);o.scale=(1.2,)*3;o.location=(a,b,-.32);o.rotation_euler=(0,0,z);s.sc.collection.objects.link(o)
    s.cam((4,-27,14.5),(8,30,1.),50);s.RK=dict(mist=(60,260),hazemax=.42,ex=.3);return s
CAIR=((0,-62,40),(0,26,2),50)
def air(v,**k):
    top=v>.5;s=Scene(el=46,az=-128,clouds=.35,sunk=1.75,**k);X,Y=s.grid(-150,150,-60,330,1700,1900);n=(fbm(X*.03,Y*.03,6)-.5)*2;h=n*2.2+fbm(X*.8,Y*.8,4)*.12+rid(X*.012,Y*.012,7)*26*sm(190,280,Y);cx=26+18*np.sin(Y*.028+.4)+Y*.10;d=np.abs(X-cx);h=mix(h,-2.6,np.exp(-(d/4.6)**4)*sm(230,180,Y));h=np.maximum(h,np.where(d>5,.35,-9));u=(np.floor(X/14+np.floor(Y/11)*.41)*7+np.floor(Y/11)*3)%6;F=np.stack([lin(q) for q in((120,148,64),(202,182,104),(92,124,54),(164,134,88),(146,162,86),(214,198,126))])[u.astype(int)%6]*(.75+.5*fbm(X*.6,Y*.6,5)[...,None])*(1+.09*np.sin(np.where(u%2<1,X,Y)*3.2+u))[...,None];C=np.hypot(X+22,(Y-34)*.9)+n*7;inc=(C<27)&(d>7);gx=np.abs((X/5.4)%1-.5)*5.4;gy=np.abs((Y/5.4)%1-.5)*5.4;st=((gx<.34)|(gy<.34))&inc;ry=np.abs(Y-36-5*np.sin(X*.03));rx=np.abs(X+22-4*np.sin(Y*.04));road=((ry<.7)|(rx<.7))&(d>5.2);wood=sm(.55,.60,fbm(X*.022+5,Y*.022+2,5))*(C>32);col=bl(F,green(X,Y,(66,98,40),(92,116,52)),wood);col=np.where(inc[...,None],lin((150,146,128))*(.75+.5*fbm(X,Y,4)[...,None]),col);col=np.where((st|road)[...,None],lin((112,110,106)),col);s.land(h,col,fine=3,bump=.8);s.water(h,-.2,deep=(22,82,102),shal=(94,144,128),k=1.,wave=.3,ws=1.);r=np.random.default_rng(4);A=[]
    for i in range(-14,8):
        for j in range(0,14):
            for a in(-1.5,0,1.5):
                for b in(-1.3,1.3):
                    x,y=(i+.5)*5.4+a,(j+.5)*5.4+b;jj=int((y+60)/390*1899);ii=int((x+150)/300*1699)
                    if inc[jj,ii] and not road[jj,ii] and r.random()<.88:A.append((x,y,h[jj,ii]))
    A=np.array(A);big=np.hypot(A[:,0]+22,A[:,1]-34)<8;s.scatter(SC.houses(),A[~big],np.full((~big).sum(),.95),rot=np.where(r.random((~big).sum())<.5,1.5708,0.),seed=2);s.scatter(SC.towers(),A[big],np.full(big.sum(),.9),rot=np.zeros(big.sum()),seed=3);dd=cKDTree(A[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);edge=(np.minimum(np.abs((X/14+np.floor(Y/11)*.41)%1-.5),.5)>.486)|(np.abs((Y/11)%1-.5)>.486);den=(wood*.85+edge*.35+np.exp(-((d-7)/1.8)**2)*.5+inc*.05*(~st))*(d>5.6)*(dd>1.4)*(~road);s.forest(h,den,150000,1.7,kinds=(0,1,0,2),seed=4)
    if top:s.cam((4,26,300),(4,26.01,0),40);c=s.sc.camera.data;c.type='ORTHO';c.ortho_scale=104;s.sc.camera.rotation_euler=(0,0,0);s.RK=dict(mist=(900,1000),hazemax=0,ex=.45)
    else:s.cam(*CAIR);s.RK=dict(mist=(90,420),hazemax=.45,ex=.4)
    return s
def ccam(v):
    f=float(sm(.1,.95,v));el=mix(.44,1.5707,f);az=mix(.34,0,f);D=mix(50,53,f);return f,(D*math.cos(el)*math.sin(az),-D*math.cos(el)*math.cos(az)-1e-3,D*math.sin(el)+1.5*(1-f)),(0,0,2.*(1-f))
def contour(v,**k):
    f,pos,look=ccam(v);s=Scene(el=mix(36,62,f),az=mix(-105,-60,f),clouds=.3,sunk=1.75,**k);X,Y=s.grid(-80,80,-34,120,1700,1640);x=X/5;z=-Y/5;hh=1.9*np.exp(-((x+1.7)/1.15)**2-((z+.3)/1.3)**2)+1.25*np.exp(-((x-2.1)/1.7)**2-((z-.7)/1.)**2)+fbm(X*.045+2,Y*.045+5,5)*.62+.02;far=sm(22,70,Y)*rid(X*.018+2,Y*.018,7)*3.2;H=(hh+far)*5;q=H/1.;gy,gx=np.gradient(gf(q,1.2),154/1639,160/1699);g_=np.hypot(gx,gy)+.02;de=np.abs(q-np.round(q))/g_;ix=np.round(q).astype(int)%5==0;w=np.where(ix,mix(.15,.20,f),mix(.085,.115,f));line=sm(w*1.35,w*.75,de)*sm(.5,.35,np.abs(q-np.round(q))/1.)*sm(.05,.16,g_)
    rough=fbm(X*.9,Y*.9,5)-.3;h=(H+rough*.22*(1-f))*mix(1,.012,f);nat=green(X,Y,(78,110,46),(118,132,62));sl=np.hypot(*np.gradient(H,154/1639,160/1699));nat=bl(nat,rock(X,Y,H,.6,(150,134,112),(108,96,82)),sm(1.1,1.7,sl+(fbm(X*.4,Y*.4,4)-.5)*.8)*.9);nat=bl(nat,lin((176,160,100)),sm(8.4,10.2,H)*.6);wood=sm(.50,.56,fbm(X*.055+7,Y*.055+3,5))*sm(6.5,5.5,H)*sm(1.1,.8,sl)*(np.abs(line)<.3);t=np.clip(H/10,0,1)[...,None];mp=lin((206,226,178))*(1-t)+lin((240,222,164))*t;mp=np.where(t>.6,lin((240,222,164))*(1-(t-.6)/.4)+lin((222,184,138))*(t-.6)/.4,mp);mp=bl(mp,lin((168,206,146)),sm(.50,.52,fbm(X*.055+7,Y*.055+3,5))*sm(6.5,5.5,H)*.85);col=nat*(1-f**1.2)+mp*.95*f**1.2;lc=np.where(ix[...,None],lin((92,44,18)),lin((150,84,40)));lc=lc*f+(lin((250,240,214))*.95)*(1-f)*1. if f<.5 else lc;col=bl(col,lc,line*mix(.80,.95,f));s.land(h,col,rough=np.full(X.shape,.95),fine=4,bump=1.2*(1-f)+.01)
    if f<.45:s.forest(h,wood*.75*(np.abs(X)<78),60000,mix(1.35,.2,f/.45),kinds=(0,1,2),seed=5)
    s.cam(pos,look,50)
    if f>.97:s.sc.camera.rotation_euler=(0,0,0)
    s.RK=dict(mist=(70,260),hazemax=.35*(1-f),ex=mix(.4,-.42,f));return s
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
