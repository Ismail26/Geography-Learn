"""Sun angle at seven latitudes and the cutaway Pacific for El Nino. python land5.py W H SPP OUT scene:value ..."""
import sys
A5=sys.argv[1:];sys.argv=['x']
from land4 import *
import scenes as SC
ARG=A5
def sunang(v,**k):
    i=round(v*6);la=v*88;s=Scene(el=max(5.5,90-la),az=-90,clouds=(.55,.3,.05,.4,.45,.3,.12)[i],sunk=(1.5,1.6,1.6,1.8,2.1,2.8,3.4)[i],**k);X,Y=s.grid(-90,90,-24,180,1150,1300)
    n=fbm(X*.08,Y*.08,6)-.5;R=np.hypot((X+2)/1.5,Y-6);fl=sm(12,30,R);far=rid(X*.018+3+i,Y*.018,7);h=(fbm(X*.04+i*3,Y*.04,6)*3.2-1)*fl+fbm(X*.8,Y*.8,5)*.07+far*(9,5,12,14,16,9,5)[i]*sm(75,150,Y)
    if i==2:
        w=X*.16+1.6*fbm(X*.03,Y*.04,4);p=w-np.floor(w);h=h+np.where(p<.72,(p/.72)**1.25,np.clip((1-p)/.28,0,1))*4.2*sm(30,60,Y)*sm(120,90,Y)
    if i==6:h=h+rid(X*.05,Y*.10,6)*1.6*fl
    sl,_,_=s.slope(h);z=h+n*4;C=[((62,92,40),(86,108,50)),((176,154,84),(150,140,74)),((214,166,108),(192,142,92)),((84,114,48),(112,130,60)),((92,104,60),(116,114,76)),((132,116,78),(112,84,58)),((226,234,242),(206,220,234))][i];col=green(X,Y,*C)
    col=bl(col,rock(X,Y,h,.8 if i==2 else 0),sm(.7,1.2,sl)*(i!=6)*(1 if i!=2 else sm(110,125,Y)))
    sn=(99,99,99,13,8,4,-9)[i];col=bl(col,np.array([.80,.85,.91]),sm(sn,sn+2.5,z)*sm(2.2,1.2,sl));m=fbm(X*.16+4,Y*.16,5)
    if i==5:col=bl(col,np.array([.80,.85,.91]),sm(.53,.60,m)*.9)
    s.land(h,col,rough=np.full(h.shape,.6 if i==6 else .93),fine=3.2,bump=1.1 if i!=6 else .6)
    ok=((Y>17)|(np.abs(X)>19+(Y+22)*.62))*(R>13.5)*(sl<1.)*sm(9,14,R+fbm(X*.2,Y*.2,4)*4);f=fbm(X*.06+3,Y*.06+8,5)
    for d,N,sz,kd,sd in{0:[(np.ones(X.shape),90000,4.4,(0,1),4),(np.full(X.shape,.5),30000,6.2,(1,0),9)],1:[(np.full(X.shape,.05),16000,3.6,(1,0),4)],2:[(np.full(X.shape,.01),16000,.8,(1,),4)],3:[(sm(.42,.55,f),40000,3.6,(0,1),4)],4:[(sm(.32,.44,f)*.95,70000,3.4,(2,3),4)],5:[(sm(.5,.6,f)*.10,20000,.8,(2,),4)],6:[]}[i]:s.forest(h,ok*d*(Y<150),N,sz,kinds=kd,seed=sd)
    if i in(1,3,5):
        r=np.random.default_rng(3);T=[]
        for kk in range(3):
            V=[];F=[]
            for b in range(22):
                an=r.uniform(0,6.28);ox,oy=r.normal(0,.2,2);le=r.uniform(.6,1.);bx,by=math.cos(an)*.4*le,math.sin(an)*.4*le;w=.02;px,py=-math.sin(an)*w,math.cos(an)*w;q=len(V);V+=[(ox-px,oy-py,0),(ox+px,oy+py,0),(ox+bx*.4,oy+by*.4,le*.6),(ox+bx,oy+by,le)];F+=[(q,q+1,q+2),(q+2,q+1,q+3)]
            me=bpy.data.meshes.new('t');me.from_pydata(V,[],F);mt=bpy.data.materials.new('t');b=nt(mt).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*(lin(((190,166,92),(168,152,84),(206,182,108))[kk]) if i==1 else lin(((92,122,50),(110,136,60),(84,108,46))[kk]) if i==3 else lin(((150,120,70),(130,92,60),(120,116,72))[kk])),1);me.materials.append(mt);T.append(me)
        N=70000 if i==1 else 60000 if i==3 else 26000;yy=-14+(r.random(N)**1.8)*60;xx=(r.random(N)-.5)*(26+(yy+18)*1.4);jj=((yy+24)/204*1299).astype(int);ii=((xx+90)/180*1149).astype(int);s.scatter(T,np.stack([xx,yy,h[jj,ii]-.02],1),(.55 if i==1 else .24 if i==3 else .2)*(.5+.8*r.random(N)),seed=5)
    s.cam((0,-22,7.5),(0,14,4.2),50);s.RK=dict(mist=(50,260),hazemax=(.55,.45,.40,.42,.42,.45,.5)[i],ex=(.35,.45,.35,.5,.6,.9,1.0)[i]);return s
def th(x,v):u=np.clip((x+22)/44,0,1);return -((mix(352,206,u)-186)*(1-v)+(mix(300,276,u)-186)*v)*.064
def enso(v,**k):
    s=Scene(el=44,az=-150,clouds=.22,sunk=1.8,**k);X,Y=s.grid(-110,110,0,240,1400,1000);n=fbm(X*.10,Y*.10,6)-.5;lv=lambda x:mix(.75,-.2,v)*np.clip(-x/26,-1,1)
    def H(X,Y,n):
        a=-21.5+n*7+2.5*np.sin(Y*.12+1)+Y*-.02;b=20.8+n*4+2*np.sin(Y*.09)+Y*.10;L=sm(a+1.2,a-3.5,X)*sm(70,52,Y+n*20);Q=sm(b-1.,b+3.,X);h=-13+L*14.2+Q*14.0
        d=np.hypot(X+31,Y-24);h=np.maximum(h,np.where(L>.6,9.5*np.clip(1-d/13,0,1)**1.5+1.0,-99));h=h+L*(fbm(X*.12,Y*.12,6)*2.6-.8)*sm(0,5,a-X)
        r=rid(X*.045+2,Y*.045,8);h=h+Q*(sm(b+3,b+24,X)*(5+r*15)+r*1.2);return h
    h=H(X,Y,n)+fbm(X*.9,Y*.9,5)*.10;h=erode(h,s.cell,4,tal=1.6);sl,_,_=s.slope(h);z=h+n*4;W=X<0
    gw=green(X,Y,tuple(mix(np.array((58,96,40)),np.array((136,124,66)),v*.75)),tuple(mix(np.array((82,112,48)),np.array((158,136,78)),v*.75)));ge=green(X,Y,tuple(mix(np.array((190,156,112)),np.array((126,136,72)),v*.8)),tuple(mix(np.array((160,126,90)),np.array((108,122,62)),v*.8)))
    col=np.where(W[...,None],gw,ge);col=bl(col,rock(X,Y,h),np.maximum(sm(.9,1.5,sl),sm(9,13,z)));col=bl(col,np.array([.84,.87,.92]),sm(13.5,16,z)*sm(2.4,1.3,sl));col=bl(col,lin((222,204,160)),sm(.55,.15,h-lv(X)));s.land(h,col,fine=3,bump=1.3)
    # sea surface, tinted by its temperature
    T=np.clip(mix(sm(26,-24,X),.72+.2*sm(-20,10,X),v)-sm(8,21,X)*(1-v)*.4,0,1)[...,None];f=sm(0,1.6,lv(X)-h)[...,None];wc=lin((14,58,96))*(1-T)+lin((46,150,160))*T;wc=wc*f+lin((110,196,180))*(1-f);D=np.clip(lv(X)-h,0,9);fo=np.clip(sm(.5,.05,D)*(h<lv(X))*(.2+fbm(X*1.1,Y*1.1,5)),0,1);s.water(h,lv(X),k=1.2,wave=.6,ws=.8,foam=fo,col=wc)
    den=sm(1.4,.8,sl)*(h>lv(X)+.8);s.forest(h,den*W*sm(.30,.42,fbm(X*.12+3,Y*.12+8,5))*(1-.35*v),60000,1.15,kinds=(0,1),seed=4);s.forest(h,den*(~W)*(.03+.35*v)*(h<8),30000,.9,kinds=(1,0),seed=6)
    top=lambda x:np.maximum(lv(x),H(x,np.zeros_like(x),fbm(x*.10,np.zeros_like(x),6)-.5))
    def strat(x,z,n):
        g=H(x,np.zeros_like(x),fbm(x*.10,np.zeros_like(x),6)-.5);rk=SC.tex(SC.layers(z,n,SC.STR,1.5),x,z);t=th(x,v)+(fbm(x*.18,z*.3,4)-.5)*1.1;w=sm(-1.5,1.6,z-t);dp=np.clip((z-t)/6,0,1)
        warm=lin((232,66,22))*(1-.35*(1-dp))[...,None]+lin((40,30,0))*(1-dp)[...,None];cold=lin((10,74,140))*(1-.72*sm(0,-10,z-t))[...,None];mid=lin((232,160,40));q=w[...,None];c=np.where(q>.5,mid*(1-(q-.5)*2)+warm*(q-.5)*2,cold*(1-q*2)+mid*q*2);c=c*(.88+.24*fbm(x*.35,z*1.1,5))[...,None];return np.where((z<g)[...,None],rk,c*.98)
    SC.wall(s,-46,46,top,-22.,strat,bump=.5,dim=.72)
    cx=mix(-20,9,v);r=np.random.default_rng(5);P=[];RR=[]
    for i in range(150):
        u=r.random()**.85;w=mix(6.6,4.2,u);P.append((cx+r.normal(0,.55)*w,34+r.normal(0,.5)*w,8.8+u*12.5));RR.append(r.uniform(1.4,2.7)*mix(1.1,.8,u))
    for i in range(60):P.append((cx+r.uniform(-15,15),36+r.normal(0,5),8.6+abs(r.normal(0,1.6))));RR.append(r.uniform(1.2,2.1))
    clouds_(s,np.array(P),np.array(RR),base=7.6,name='cb',vox=.24);rainvol(s,cx-8,cx+8,28,42,-.5,8.4,dens=.22)
    for j,(dx,y,w) in enumerate(((mix(26,-26,v),70,9),(mix(34,30,v)*(1 if v<.5 else -1.),95,11))):p,rd=cumulus(cx+dx,y,9,w,4,50+j,n=40);clouds_(s,p,rd,base=9,name=f'f{j}',vox=.42)
    s.cam((0,-62,10),(0,0,3.6),47);s.RK=dict(mist=(90,380),hazemax=.5,ex=.45);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(fn,**getattr(q,'RK',{}))
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
