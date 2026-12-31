"""Map making: one landscape from straight above, with the true land cover known everywhere. python land16.py W H SPP OUT scape:0"""
import sys
A16=sys.argv[1:];sys.argv=['x']
from land15 import *
ARG=A16
def scape(v,**k):
    s=Scene(el=40,az=-55,clouds=0,sunk=1.9,**k);X,Y=s.grid(-84,84,-54,54,2400,1550);q=(fbm(X*.05,Y*.05,6)-.5)*2;q2=(fbm(X*.16+5,Y*.16,5)-.5)*2;r=np.random.default_rng(5)
    lake=np.hypot((X+55)/23,(Y-27)/16)+q*.42+q2*.10;px=np.linspace(-54,84,420);py=6+(-9)*np.sin((px+46)*.062)-.10*(px+46)+3.2*np.sin(px*.17)*sm(-36,-14,px)+7*sm(-44,-54,px);d=np.full(X.shape,1e9)
    for a,b in zip(px,py):d=np.minimum(d,np.hypot(X-a,Y-b))
    rw=1.7+.5*q2;riv=d-rw;wet=(lake<1)|(riv<0);bank=np.minimum((lake-1)*18,riv);h=np.where(wet,-1.4,.5)+0;h=mix(-1.5,.55,sm(-.9,.9,np.clip(bank,-3,3)))+q*.35*sm(1,6,bank)+fbm(X*1.3,Y*1.3,4)*.06
    # parcels
    u=np.floor((X+3*np.sin(Y*.03))/15);w=np.floor((Y+2*np.sin(X*.04))/10.5);id_=((u*7+w*13+((u*w)%5))%7).astype(int);C=np.stack([lin(c) for c in((96,142,52),(206,186,108),(126,158,66),(74,122,44),(186,170,92),(148,160,78),(112,150,58))]);rot=(id_%2);st=np.sin(np.where(rot,X,Y)*5.5);F=C[id_]*(.80+.32*fbm(X*.7,Y*.7,5)+.09*st)[...,None];ex=np.abs(((X+3*np.sin(Y*.03))/15)%1-.5)*15;ey=np.abs(((Y+2*np.sin(X*.04))/10.5)%1-.5)*10.5;hed=(ex>7.25)|(ey>5.0);F=np.where(hed[...,None],lin((96,112,56)),F);cls=np.full(X.shape,2);col=F
    # centre pivots
    for cx,cy,R,cc in((-14,-34,10.5,(66,128,44)),(9,-40,8.,(110,152,56))):
        R0=np.hypot(X-cx,Y-cy);an=np.arctan2(Y-cy,X-cx);m=R0<R;pat=lin(cc)*(.86+.12*np.sin(R0*5.2)+.18*fbm(X*.8,Y*.8,4))[...,None];pat=np.where(((np.abs(((an-.7+math.pi)%(2*math.pi))-math.pi)*R0<.22)&m)[...,None],lin((214,206,180)),pat);col=np.where(m[...,None],pat,col);sq=(np.maximum(abs(X-cx),abs(Y-cy))<R+.6)&~m;col=np.where(sq[...,None],lin((176,158,104))*(.85+.3*fbm(X,Y,4))[...,None],col)
    # orchard
    orch=(X>22)&(X<44)&(Y>-49)&(Y<-32);col=np.where(orch[...,None],green(X,Y,(128,148,76),(142,152,84)),col)
    # forest
    wood=((X<-30+q*15)&(Y<2+q*13)&(lake>1.10))|((lake<1.75)&(lake>1.16)&(Y>30)&(X<-40))|((np.hypot((X+4)/12,(Y-43)/7)+q*.35)<1);wood&=(riv>1.4);cls=np.where(wood,1,cls);col=np.where(wood[...,None],green(X,Y,(46,68,32),(60,82,38)),col)
    # quarry
    Q=np.hypot((X-65)/15,(Y+37)/12)+q2*.13+q*.12;qr=Q<1;ring=np.floor(np.clip(1-Q,0,1)*7)/7;h=np.where(qr,h-ring*9,h);col=np.where(qr[...,None],lin((206,184,148))*(.72+.34*fbm(X*.9,Y*.9,6)+.10*np.sin((1-Q)*44))[...,None],col);cls=np.where(qr,4,cls);bare2=(np.hypot((X-20)/9,(Y+17)/5.5)+q2*.2)<1;col=np.where(bare2[...,None],lin((176,142,104))*(.75+.45*fbm(X,Y,5))[...,None],col);cls=np.where(bare2,4,cls)
    # town
    B=8.;tw=(X>13+q*2)&(Y>9+q)&(riv>2.6);ox,oy=X-17,Y-12;rx=np.abs((ox/B+.5)%1-.5)*B;ry=np.abs((oy/B+.5)%1-.5)*B;road=(rx<.62)|(ry<.62);park=(np.abs(X-37)<3.4)&(np.abs(Y-32)<3.4);tc=np.where(road[...,None],lin((120,120,124)),bl(lin((150,148,132))*(.8+.35*fbm(X,Y,5))[...,None],green(X,Y,(96,124,60),(118,140,72)),sm(.46,.54,fbm(X*.55+3,Y*.55,3))*(np.hypot(X-37,Y-32)>14)));tc=np.where(park[...,None],green(X,Y,(84,122,50),(108,136,62)),tc);col=np.where(tw[...,None],tc,col);cls=np.where(tw,np.where(park,2,3),cls)
    # roads out, power station yard, marina quay
    rd=(np.abs(Y-(-24+.04*X+2*np.sin(X*.05)))<.5)&(X>-28)|(np.abs(X-(3+.05*Y))<.5)&(Y>-54)|(np.abs(Y-9.2)<.5)&(X>3)&(X<16);rd&=~wood;col=np.where(rd[...,None],lin((178,174,164)),col);cls=np.where(rd,3,cls)
    yard=(np.abs(X+9)<9.5)&(np.abs(Y-19)<8)&(riv>1.5);col=np.where(yard[...,None],lin((168,164,154))*(.85+.3*fbm(X,Y,4))[...,None],col);cls=np.where(yard,3,cls);sh=(bank>0)&(bank<.5+.3*q2)&~yard;col=np.where(sh[...,None],lin((196,178,134)),col);col=bl(col,lin((90,96,70)),sm(.1,-.6,h)*(~qr));h=np.where(yard|tw&(bank>1),np.maximum(h,.5),h);cls=np.where(wet,0,cls);h=np.where(rd&wet,h,h)
    s.land(h,col,fine=6,bump=1.);s.water(np.where(wet|(bank<1.5),h,9),0.,deep=(12,58,78),shal=(52,112,112),k=1.3,wave=.22,ws=1.5,rough=.12);G=lookup(h,s.g);cl_=lookup(cls,s.g)
    s.forest(h,wood*1.,70000,2.5,kinds=(0,1,2,3),seed=4);T=[(x,y,float(G(x,y))) for x in np.arange(23,44,2.1) for y in np.arange(-48,-32,2.1)];s.scatter([s.kinds()[0],s.kinds()[1]],T,np.full(len(T),1.45),seed=2);n=2600;x,y=r.uniform(-84,84,n),r.uniform(-54,54,n);hd=lookup(hed*1.,s.g)(x,y)>.5;ok=hd&(cl_(x,y)==2)&(r.random(n)<.8)&~((x>21)&(x<45)&(y<-30))&(np.hypot(x+14,y+34)>11.6)&(np.hypot(x-9,y+40)>9.2);s.scatter([s.kinds()[0],s.kinds()[1]],np.stack([x,y,G(x,y)],1)[ok],r.uniform(1.1,1.8,ok.sum()),seed=3)
    H=SC.houses();A=[];TW_=[];WH=[];ST=[]
    for i in range(0,9):
        for j in range(0,6):
            bx,by=17+i*B+4,12+j*B+4
            if abs(bx-37)<4 and abs(by-32)<4:continue
            ware=(i>=6 and j<=1);cen=math.hypot(bx-37,by-32)<13
            if ware:WH.append((bx,by));continue
            for a in(-2.1,0,2.1) if not cen else(-1.6,1.6):
                for b in(-1.9,1.9) if not cen else(-1.6,1.6):
                    x_,y_=bx+a+r.normal(0,.08),by+b+r.normal(0,.08)
                    if cl_(x_,y_)!=3 or cl_(x_+1,y_+1)!=3 or abs(x_)>83 or abs(y_)>53:continue
                    (TW_ if cen else A).append((x_,y_,.5));cen or ST.append((x_+1.05,y_+r.uniform(-.8,.8),.5))
    s.scatter(H,A,r.uniform(.95,1.1,len(A)),rot=r.integers(0,2,len(A))*math.pi/2,seed=2);k_=0
    for x_,y_,z_ in TW_:s.scatter([SC.bld(f'c{k_}',2.4,2.4,r.uniform(2.,6.),((216,206,190),(190,198,206),(206,168,142),(228,224,214))[r.integers(4)],fl=.62)],[(x_,y_,.5)],np.array([1.]),rot=np.array([0.]),seed=1);k_+=1
    for i,(x_,y_) in enumerate(WH):cl_(x_,y_)==3 and box3(s,x_,y_,1.3,6.3,5.2,1.7,((196,202,208),(172,92,72),(208,204,192),(120,142,160))[i%4],.5)
    s.scatter([s.kinds()[0],s.kinds()[1]],[t for t in ST if r.random()<.5],.9,seed=6)
    # stadium by the park road
    # power station: hall, two chimneys, cooling towers, tanks
    box3(s,-10,17,1.8,8,4.4,2.8,(206,204,198),.6);box3(s,-10,21.4,1.3,6,2.4,1.8,(150,160,168),.6)
    for x_ in(-15.6,-13.4):cyl(s,x_,22.6,.3,15.5,.42,(214,206,196),.6);cyl(s,x_,22.6,13.2,14.4,.46,(200,60,48),.6)
    for x_,y_ in((-3.6,22.),(-3.6,15.6)):
        Pz=[(2.5-1.0*math.sin(t*2.2),.4+t*5.4) for t in np.linspace(0,1,14)];n_=40;V=[(x_+R*math.cos(a),y_+R*math.sin(a),z) for R,z in Pz for a in np.linspace(0,6.283,n_+1)[:-1]];F_=[(i*n_+j,i*n_+(j+1)%n_,(i+1)*n_+(j+1)%n_,(i+1)*n_+j) for i in range(13) for j in range(n_)];pmesh(s,'ct',V,F_,(214,212,206),rough=.8)
    box3(s,3.1,2.2,.55,1.5,8.5,.35,(196,192,184),.8)
    # marina on the lake's east shore
    hb=[boat('m1',(210,60,44)),boat('m2',(238,238,232),cab=False),boat('m3',(40,90,150))]
    ys=np.linspace(20,33,5);lk=lookup(lake,s.g)
    for y_ in ys:
        x_=-30.
        while float(lk(x_,y_))>.985 and x_>-60:x_-=.1
        box3(s,x_-2.6,y_,.18,6.2,.5,.16,(170,146,112),.8)
        for j in range(4):
            for sg in(-1,1):
                if r.random()<.82:o=bpy.data.objects.new('mb',hb[r.integers(3)]);o.scale=(.62,)*3;o.location=(x_-1.4-j*1.25,y_+sg*1.25,-.05);o.rotation_euler=(0,0,math.pi/2*sg);s.sc.collection.objects.link(o)
    for x_,y_ in((-60,30),(-66,24),(-52,36)):o=bpy.data.objects.new('mb',hb[1]);o.scale=(.8,)*3;o.location=(x_,y_,-.05);o.rotation_euler=(0,0,r.uniform(0,6));s.sc.collection.objects.link(o)
    s.cam((0,0,100),(0,.01,0),40);s.sc.camera.rotation_euler=(0,0,0);c=s.sc.camera.data;c.type='ORTHO';c.ortho_scale=160;s.RK=dict(mist=(900,1000),hazemax=0,ex=.20)
    gx=(np.arange(320)+.5)/320*160-80;gy=50-(np.arange(200)+.5)/200*100;XX,YY=np.meshgrid(gx,gy);s.truth=cl_(XX,YY).astype('u1');s.truth[(XX>22)&(XX<44)&(YY>-49)&(YY<-32)]=2;return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    q=scape(0,W=W_,H=H_2,spp=SP);np.save(f'{OUT}/scape_truth.npy',q.truth);print(np.bincount(q.truth.ravel())/64000);q.render(f'{OUT}/scape_0',**q.RK);print('ok')
