"""Satellite-style view of one high and one low, for each hemisphere, from the same pressure field the page draws. Clouds are carried along the wind to give real spiral bands."""
import numpy as np,sys
from PIL import Image
from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf,zoom
sys.path.insert(0,'/home/claude/hd')
Image.MAX_IMAGE_PIXELS=None
D='/home/claude/dl/x_three-globe-2.45.7/package/example/'
rng=np.random.default_rng(7);P=rng.random((256,256)).astype('f4')
def vn(x,y):
    i=np.floor(x).astype(int);j=np.floor(y).astype(int);f=x-i;g=y-j;u=f*f*f*(f*(f*6-15)+10);v=g*g*g*(g*(g*6-15)+10)
    a=P[j&255,i&255];b=P[j&255,(i+1)&255];c=P[(j+1)&255,i&255];d=P[(j+1)&255,(i+1)&255];return (a+(b-a)*u)*(1-v)+(c+(d-c)*u)*v
def fbm(x,y,o=6,g=.5):
    s=0;a=.5
    for _ in range(o):s=s+a*vn(x,y);x,y=x*1.62-y*1.18+5.3,x*1.18+y*1.62+9.1;a*=g
    return s
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
H_=(190,190);L_=(450,215)
def p(x,y):return 1013+21*np.exp(-((x-H_[0])/150)**2-((y-H_[1])/125)**2)-27*np.exp(-((x-L_[0])/125)**2-((y-L_[1])/110)**2)+np.sin(x*.012+y*.008)
def vel(x,y,N,ang=1.13):
    e=2.;gx=(p(x+e,y)-p(x-e,y))/(2*e);gy=(p(x,y+e)-p(x,y-e))/(2*e);a,b=-gx,-gy;C,S=np.cos(ang),np.sin(ang)*N;return a*C-b*S,a*S+b*C
def make(N,box,fn,W=1280,HH=800):
    lon0,lon1,lat=box;X,Y=np.meshgrid(np.linspace(0,640,W),np.linspace(0,400,HH));sc=(lon1-lon0)/640
    # ground: NASA Blue Marble with relief shading and extra fine grain; local flat projection around the centre latitude
    E=np.asarray(Image.open(D+'img/earth-blue-marble.jpg').convert('RGB')).astype('f4')/255;T=np.asarray(Image.open(D+'img/earth-topology.png').convert('L').resize((4096,2048),Image.BICUBIC)).astype('f4')/255;Wt=np.asarray(Image.open(D+'img/earth-water.png').convert('L').resize((4096,2048),Image.BICUBIC)).astype('f4')/255
    la=lat-(Y-200)*sc;lo=(lon0+lon1)/2+(X-320)*sc/np.cos(np.radians(la));w=(fbm(X*.12,Y*.12,5)-.5)*.35;px=((lo+w+180)/360*4096)%4096;py=(90-la+w*.7)/180*2048
    g=np.stack([mc(E[...,i],[py,px],order=3,mode='wrap') for i in range(3)],-1);t=mc(T,[py,px],order=3,mode='wrap');wt=sm(.35,.65,mc(Wt,[py,px],order=1,mode='wrap'))
    if wt[mc(E[...,2],[py,px],order=1,mode='wrap')>.5].size and np.corrcoef(wt.ravel(),(g[...,2]-g[...,0]).ravel())[0,1]<0:wt=1-wt
    t=t+(fbm(X*.35,Y*.35,6)-.5)*.045*(1-wt);gy,gx=np.gradient(gf(t,.8));sh=np.clip(1+(-gx*.8-gy*.6)*15,.68,1.4);g=np.clip(g,0,1)**.86;land=g*sh[...,None]*(.82+.36*fbm(X*.5,Y*.5,5)[...,None])*1.25;sea=np.array([.018,.075,.165])*(1+.5*(fbm(X*.02,Y*.03,5)[...,None]-.5))+g*np.array([.12,.18,.22]);col=land*(1-wt[...,None])+sea*wt[...,None]
    # clouds: follow the wind backwards, then look up where the air came from
    def back(n,dt,ang):
        x,y=X.copy(),Y.copy()
        for _ in range(n):
            u,v=vel(x,y,N,ang);x-=u*dt;y-=v*dt
        return x,y
    dL=np.hypot((X-L_[0])/1.12,Y-L_[1]);an=np.arctan2(Y-L_[1],X-L_[0])*N;dH=np.hypot((X-H_[0])/1.2,Y-H_[1])
    x1,y1=back(110,9.,1.42);x2,y2=back(34,9.,1.40)
    n1=fbm(x1*.030+3,y1*.030+7,7,.55);n2=fbm(x2*.045+11,y2*.045+2,7,.56);n3=fbm(X*.16,Y*.16,6,.55)
    # log spiral arms: warm front curl, cold front tail
    sp=lambda o,k:np.cos(an+k*np.log(dL/60+.05)+o);arm=sm(.35,1.,sp(.4,2.1))*sm(12,38,dL)*sm(235,120,dL);dry=sm(.25,.95,sp(2.35,2.1))*sm(6,30,dL)*sm(190,90,dL)
    den=.50*arm+.62*np.exp(-(dL/64)**2)+.30*np.exp(-(dL/135)**2)-.75*dry*(dL>8)
    c=den*1.15+(n1-.47)*1.9+(n2-.5)*1.1+(n3-.5)*.35-.60*np.exp(-(dH/150)**2)-.10
    far=sm(250,330,dL)*sm(170,235,dH);c=c+far*((n2-.5)*1.2+.05)
    a=sm(.12,.62,c)*.97
    # fair-weather specks over the sea near the high, open-cell clouds in the cold air behind the low
    hgt=gf(np.clip(c,0,1.6),1.)*1.0+n3*.12;hy,hx=np.gradient(hgt);lit=np.clip(1+(-hx*.8-hy*.6)*7.5,.50,1.18);cl=np.array([.955,.965,.985])*(.80+.20*sm(.2,1.1,c))[...,None]*np.where(lit<1,.45+.55*lit,lit)[...,None]
    lum=(.80+.20*sm(.2,1.1,c))*np.where(lit<1,.45+.55*lit,lit);hz=np.array([.45,.62,.85]);g=np.clip(col*.94+hz*.045,0,1)
    Image.fromarray((g*255).astype('u1')).resize((960,600),Image.LANCZOS).save(fn);Image.fromarray((np.clip(np.stack([a,lum*.85,a*0],-1),0,1)*255).astype('u1')).resize((960,600),Image.LANCZOS).save(fn.replace('.png','_m.png'))
if __name__=='__main__':
    make(1,(-112,-60,41),'fin/pressure_0.png');make(-1,(122,178,-38),'fin/pressure_1.png')
