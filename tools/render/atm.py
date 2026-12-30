"""views from a given height: single scattering in a spherical atmosphere (Rayleigh, haze, ozone) over procedural land, sea and cloud"""
import sys,os,math,numpy as np
from PIL import Image
sys.argv=[sys.argv[0]]+sys.argv[1:]
exec(open('bl.py').read().split('# ---------- scene ----------')[0].replace('import bpy,numpy','import numpy'))
Re=6371.;Ra=Re+100;bR=np.array([5.8e-3,13.5e-3,33.1e-3]);bM=3.2e-3;bO=np.array([.65e-3,1.88e-3,.085e-3]);SUN=np.array([-.62,-.38,.62]);SUN/=np.linalg.norm(SUN)
def ray(o,d,R):
    b=(o*d).sum(-1);c=(o*o).sum(-1)-R*R;q=b*b-c;s=np.sqrt(np.maximum(q,0));return -b-s,-b+s,q>0
def den(h):h=np.maximum(h,0);return np.exp(-h/8),np.exp(-h/1.2),np.maximum(0,1-np.abs(h-25)/15)
def odl(p,n=7):
    S=np.broadcast_to(SUN,p.shape);_,t,_=ray(p,S,Ra);dt=t/n;a=0;b=0;c=0
    for i in range(n):
        q=p+S*((i+.5)*dt)[...,None];x,y,z=den(np.linalg.norm(q,axis=-1)-Re);a=a+x*dt;b=b+y*dt;c=c+z*dt
    e,_,hit=ray(p,S,Re);sh=hit&(e>0);return a,b,c,~sh
T_=lambda a,b,c:np.exp(-(a[...,None]*bR+b[...,None]*bM*1.1+c[...,None]*bO))
def view(H,W=800,HH=500,fov=62,hor=.60,n=30):
    dip=math.acos(Re/(Re+H));x=(np.arange(W)+.5)/W*2-1;y=1-(np.arange(HH)+.5)/HH*2;k=math.tan(math.radians(fov/2));X,Y=np.meshgrid(x*k,y*k*HH/W);pit=-dip-math.atan((1-2*hor)*k*HH/W);cp,sp=math.cos(pit),math.sin(pit);d=np.stack([X,cp-Y*sp,sp+Y*cp],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);o=np.broadcast_to(np.array([0,0,Re+H]),d.shape)
    t0,t1,hit=ray(o,d,Ra);tn=np.maximum(t0,0);tf=np.where(hit&(t1>0),t1,0);g0,_,gh=ray(o,d,Re);gnd=gh&(g0>0);tf=np.where(gnd,g0,tf);tn=np.minimum(tn,tf);L=np.zeros(d.shape);a=np.zeros(X.shape);b=a.copy();c=a.copy();mu=(d*SUN).sum(-1);pR=3/(16*math.pi)*(1+mu*mu);g=.76;pM=3/(8*math.pi)*(1-g*g)*(1+mu*mu)/((2+g*g)*(1+g*g-2*g*mu)**1.5);u=(np.arange(n+1)/n)**1.7
    for i in range(n):
        ta=tn+(tf-tn)*u[i];tb=tn+(tf-tn)*u[i+1];dt=tb-ta;p=o+d*((ta+tb)/2)[...,None];x_,y_,z_=den(np.linalg.norm(p,axis=-1)-Re);a+=x_*dt/2;b+=y_*dt/2;c+=z_*dt/2;A,B,C,lit=odl(p);T=T_(a+A,b+B,c+C)*lit[...,None];L+=T*(x_[...,None]*bR*pR[...,None]+y_[...,None]*bM*pM[...,None])*dt[...,None];ms=T_(a,b,c)*x_[...,None]*bR*.028*dt[...,None];L+=ms;a+=x_*dt/2;b+=y_*dt/2;c+=z_*dt/2
    L*=21
    if gnd.any():
        G=o+d*np.where(gnd,g0,0)[...,None];N=G/Re;px,py=N[...,0]*Re,np.arctan2(N[...,1],N[...,2])*Re;ft=np.where(gnd,g0,1)*2*k/W
        lod=lambda s:np.clip(1.6-ft*s*1.4,0,1)
        qx,qy=px+300,py-60;land=sm(-.004,.004,fbm(qx*.0032+5.2,qy*.0032+4.4,9)-.50+.075);mt=rid(qx*.011,qy*.011,8);la=fbm(qx*.012+9,qy*.012,7)[...,None];lc=lin((62,86,40))*(1-sm(.42,.62,la))+lin((178,146,92))*sm(.42,.62,la);lc=lc*np.array([.80,1.08,.72])*(.28+1.15*mt[...,None]**1.1)*.95;pat=(((np.floor(px/.8)*7+np.floor(py/.7)*3)%5)/5-.4)*lod(1.2);lc=lc*(1+.35*pat[...,None]*sm(.5,.4,la));sn=sm(.62,.75,mt)*sm(.5,.6,fbm(qx*.004,qy*.004,4));lc=lc*(1-sn[...,None])+.8*sn[...,None];sea=lin((6,30,60))*(1+.5*fbm(px*.02,py*.02,4)[...,None]);sf=sea*(1-land[...,None])+lc*land[...,None]
        # cloud decks: large weather systems broken into small cells
        def cl(ax,ay):
            wx=ax+26*fbm(ax*.012,ay*.012,4);wy=ay+26*fbm(ax*.012+7,ay*.012,4);big=fbm(wx*.0052+1,wy*.0075+6,6);cell=fbm(wx*.10,wy*.10,6);fine=fbm(wx*.55,wy*.55,5);return sm(.45,.62,big+(cell-.5)*.62*lod(.10)+(fine-.5)*.22*lod(.55))
        e=2.4;C0=cl(px,py);Cs=cl(px+SUN[0]*e*1.4,py+SUN[1]*e*1.4);Ch=cl(px+SUN[0]*.9,py+SUN[1]*.9);A,B,C,lit=odl(G);Ts=T_(A,B,C);nl=np.clip((N*SUN).sum(-1),0,1)[...,None];sun=20*Ts*nl;amb=np.array([.10,.16,.26])*3.4
        hv=SUN-d;hv/=np.linalg.norm(hv,axis=-1,keepdims=True);gl=np.clip((hv*N).sum(-1),0,1)**160*(1-land);S=sf/math.pi*.8*(sun*(1-.62*Cs[...,None])+amb)+gl[...,None]*sun*.35;br=np.clip(.80+ (C0-Ch)*.9,.42,1.1)[...,None];K=np.array([.86,.87,.89])/math.pi*(sun*br+amb);S=S*(1-C0[...,None]*.96)+K*C0[...,None]*.96;L=np.where(gnd[...,None],L*np.array([.42,.5,.55])+S*T_(a*.7,b,c),L)
    st=np.random.default_rng(4);m=np.zeros(X.shape)
    for _ in range(520):
        i,j=st.integers(1,HH-1),st.integers(1,W-1);m[i,j]=st.random()**4+.12
    dk=np.clip(1-L.sum(-1)*3.5,0,1)**2*(~gnd);L=L*np.array([.88,1.,1.02]);im=1-np.exp(-L*.56);im=np.where(im<.0031308,im*12.92,1.055*np.maximum(im,1e-6)**(1/2.4)-.055);im=im+(m*dk)[...,None];im=np.clip(im,0,1);im=im*im*(3-2*im)*.85+im*.15
    lum=im.mean(-1,keepdims=True);im=np.clip(lum+(im-lum)*1.12,0,1);return Image.fromarray((im*255).astype('u1')),gnd
if __name__=='__main__':
    O=sys.argv[1]+'/';os.makedirs(O,exist_ok=True)
    for z in sys.argv[2:]:
        im,g=view(float(z));im.save(O+f'layers_z{z}.png');print(z,flush=True)
