"""One town for all the GIS tools: straight-down and oblique views plus its data (heights, land cover, roads, homes). 1 unit = 50 m, map 64 x 40 units = 3.2 x 2 km. python land11.py W H SPP OUT town:0 town:1"""
import sys,base64
A11=sys.argv[1:];sys.argv=['x']
from land10 import *
ARG=A11
SKY={};GS=(2300,2500)
CT=((0,-47,33),(0,-2.5,0),50)
riv=lambda x:-3+2.2*np.sin(x*.16+.5)+.8*np.sin(x*.37)
RESV=(14.,-11.5,9.,5.2)
def height(X,Y):
    dv=np.abs(Y-riv(np.clip(X,-40,40)));b=sm(2,20,X)*5.5-sm(-8,-24,X)*2.5;m=sm(6.5,18,dv+b-3.2*sm(-5,-12,Y)+(fbm(X*.09+3,Y*.09,4)-.5)*7);k=np.exp(-(((X+23)/6.5)**2+((Y+13)/5)**2));r=rid(X*.045+2.3,Y*.045+1.1,4);h=.35+.05*dv*sm(1,4,dv)+m*(1.2+6.6*r)+k*3.4+(fbm(X*.12,Y*.12,4)-.5)*.9*sm(2,6,dv);far=sm(24,60,np.maximum(np.abs(X)-10,np.abs(Y)))
    return mix(h+far*rid(X*.02,Y*.02,6)*9,-.9,np.exp(-(dv/1.25)**4))
def net():
    r=np.random.default_rng(11);S=4.1;V={};E=[]
    for i in range(-7,8):
        for j in range(-4,5):
            x=i*S+r.uniform(-.75,.75);y=j*S+riv(i*S)+S/2+r.uniform(-.6,.6)
            if abs(x)<30.5 and abs(y)<18.6 and float(height(np.array(x),np.array(y)))<2.35:V[(i,j)]=(x,y)
    MN=0;BR={-4,0,5}
    for (i,j),p in V.items():
        for d in((1,0),(0,1)):
            q=V.get((i+d[0],j+d[1]))
            if not q:continue
            cr=d==(0,1) and j==-1
            main=(d==(1,0) and j==MN) or (i==0 and d==(0,1))
            if cr and i not in BR:continue
            if not cr and not main and r.random()<.17:continue
            E.append(((i,j),(i+d[0],j+d[1]),2 if main else 1))
    ks=list(V);adj={k:set() for k in ks};[ (adj[a].add(b),adj[b].add(a)) for a,b,_ in E];best=set()
    seen=set()
    for k in ks:
        if k in seen:continue
        c={k};st=[k]
        while st:
            for n in adj[st.pop()]:
                if n not in c:c.add(n);st.append(n)
        seen|=c;best=c if len(c)>len(best) else best
    ks=[k for k in ks if k in best];ix={k:i for i,k in enumerate(ks)};return [V[k] for k in ks],[(ix[a],ix[b],m) for a,b,m in E if a in best and b in best]
def town(v,**k):
    s=Scene(**{**dict(el=45,az=-132,clouds=.3,sunk=1.8),**SKY},**k);X,Y=s.grid(-75,75,-36,130,*GS);H0=height(X,Y);V,E=net();q=(fbm(X*.06,Y*.06,6)-.5)*2;rd=np.full(X.shape,9.);mn=np.full(X.shape,9.);inn=(np.abs(X)<34)&(np.abs(Y)<22);xi,yi=X[inn],Y[inn];rr,mm=np.full(xi.shape,9.),np.full(xi.shape,9.)
    for a,b,m in E:
        p,g=np.array(V[a]),np.array(V[b]);d=g-p;t=np.clip(((xi-p[0])*d[0]+(yi-p[1])*d[1])/(d@d),0,1);e=np.hypot(xi-p[0]-t*d[0],yi-p[1]-t*d[1]);rr=np.minimum(rr,e);mm=np.minimum(mm,e) if m>1 else mm
    rd[inn]=rr;mn[inn]=mm;dv=np.abs(Y-riv(np.clip(X,-40,40)));h=H0+(fbm(X*.8,Y*.8,5)-.5)*.16;bridge=(rd<.42)&(dv<2.);h=np.where(bridge,.55,h);sl,_,_=s.slope(H0);u=(np.floor(X/4.6+np.floor(Y/3.4)*.41)*7+np.floor(Y/3.4)*3)%6;F=np.stack([lin(c) for c in((116,146,62),(202,182,104),(98,130,56),(160,134,88),(148,162,84),(182,170,102))])[u.astype(int)%6]*(.75+.5*fbm(X*.7,Y*.7,5)[...,None])*(1+.08*np.sin(np.where(u%2<1,X,Y)*5+u))[...,None]
    tw=(rd<1.7)&(np.hypot((X+4)/25,(Y+1)/13)<1.05)&(sl<.5);rs=(((X-RESV[0])/RESV[2])**2+((Y-RESV[1])/RESV[3])**2)<1;wood=(((sm(.47,.55,fbm(X*.10+5,Y*.10,5)+sm(1.6,4,H0)*.16-.05)>.5)&(H0>1.5))|(rs&(q>-.75)))&(rd>.7)&(dv>1.9);hill=sm(1.8,3.2,H0);col=bl(F,green(X,Y,(92,120,50),(126,136,68)),hill);col=np.where(wood[...,None],green(X,Y,(62,92,38),(86,110,48)),col);col=bl(col,rock(X,Y,h),sm(.95,1.5,sl));col=np.where((tw&~wood)[...,None],lin((150,146,126))*(.75+.5*fbm(X,Y,4)[...,None]),col);col=np.where((rd<np.where(mn<rd+.01,.27,.16))[...,None],lin((206,200,188)),col);col=np.where((mn<.30)[...,None],lin((112,110,112)),col);col=bl(col,lin((206,188,146)),sm(1.75,1.45,dv)*sm(1.1,1.3,dv)*(~bridge));s.land(h,col,fine=4,bump=.8);s.water(np.where(bridge,9,h),.02,deep=(20,82,108),shal=(86,144,134),k=1.4,wave=.25,ws=1.6);r=np.random.default_rng(5);G=lookup(h,s.g);A=[];T=[];C0=np.array([-3.5,2.]);W_=lookup(tw,s.g);R_=lookup(rd,s.g);D_=lookup(dv,s.g);occ=[]
    for a,b,m in E:
        p,g=np.array(V[a]),np.array(V[b]);d=g-p;L=np.hypot(*d);d/=L;nr=np.array([-d[1],d[0]]);an=math.atan2(d[1],d[0])
        for t in np.arange(.45,L-.3,.62):
            for sd in(-1,1):
                for off in(.58,1.18):
                    z=p+d*t+nr*sd*off*(1.12 if m>1 else 1);x,y=float(z[0]),float(z[1])
                    if abs(x)>31.3 or abs(y)>19.3 or not W_(x,y) or R_(x,y)<.45 or D_(x,y)<1.95 or r.random()<(.10 if off<1 else .42)+.5*sm(12,24,math.hypot(x-C0[0],(y-C0[1])*1.5)):continue
                    if any((x-o[0])**2+(y-o[1])**2<.27 for o in occ[-160:]) :continue
                    occ.append((x,y));e=math.hypot(x-C0[0],y-C0[1]);(T if e<4.4 and r.random()<.7 else A).append((x,y,float(G(x,y)),an))
    A=np.array(A);T=np.array(T);s.scatter(SC.houses(),A[:,:3],np.full(len(A),.36),rot=A[:,3],seed=2);s.scatter(SC.towers(),T[:,:3],r.uniform(.34,.52,len(T)),rot=T[:,3],seed=3);al=np.concatenate([A,T]);dd=cKDTree(al[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);edge=(np.minimum(np.abs((X/4.6+np.floor(Y/3.4)*.41)%1-.5),.5)>.47)|(np.abs((Y/3.4)%1-.5)>.47);s.forest(h,(wood*.93+(~wood)*(edge*.45*(H0<2)+.03))*(rd>.5)*(dd>.55)*(dv>1.8)*(sl<1.4),330000,.95,kinds=(0,1,0,2,3),seed=4)
    _,gx_,_=s.slope(H0);s.tmp=np.clip(np.where(rd<.2,.07,np.where(tw,.30,np.where(wood,.34,.17)))*(1+1.5*np.clip(gx_,-.6,.9))+(q*.02),.02,1)
    if v<.5:
        s.cam((0,0,200),(0,.01,0),40);c=s.sc.camera.data;c.type='ORTHO';c.ortho_scale=64;s.sc.camera.rotation_euler=(0,0,0);s.RK=dict(mist=(900,1000),hazemax=0,ex=.42)
        gx=(np.arange(160)+.5)/160*64-32;gy=20-(np.arange(100)+.5)/100*40;XX,YY=np.meshgrid(gx,gy);hh=np.maximum(height(XX,YY),0.);sc=65535/12;wq=lookup(wood,s.g)(XX,YY);tq=lookup(tw,s.g)(XX,YY);dq=np.abs(YY-riv(XX));cl_=np.where(dq<1.45,2,np.where(wq,1,np.where(tq,3,0))).astype('u1');px=lambda p:[round((p[0]+32)*10,1),round((20-p[1])*10,1)];b6=lambda a:base64.b64encode(a.tobytes()).decode()
        s.js=dict(h=b6(np.clip(hh*sc,0,65535).astype('<u2')),c=b6(cl_),V=[px(p) for p in V],E=[list(e) for e in E],B=b6(np.array([px(p) for p in al]).round().astype('<u2')),T=len(T),riv=[px((x,float(riv(np.array(x))))) for x in np.linspace(-32.5,32.5,66)],res=[(RESV[0]+32)*10,(20-RESV[1])*10,RESV[2]*10,RESV[3]*10]);print('homes',len(al),'nodes',len(V),'edges',len(E),'hmax',hh.max(),flush=True)
    else:s.cam(*CT);s.RK=dict(mist=(60,230),hazemax=.42,ex=.36)
    return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP)
            if hasattr(q,'js'):json.dump(q.js,open(fn+'.json','w'))
            q.render(fn,**getattr(q,'RK',{}))
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
