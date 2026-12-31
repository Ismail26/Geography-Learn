"""Satellite Mercator map with a separate Greenland, and night-lights ground and cities for the gravity topic."""
from sat import *
from PIL import ImageDraw,ImageFilter
import json,math
E=np.asarray(Image.open(D+'img/earth-blue-marble.jpg').convert('RGB')).astype('f4')/255;T=np.asarray(Image.open(D+'img/earth-topology.png').convert('L').resize((4096,2048),Image.BICUBIC)).astype('f4')/255;w0=np.asarray(Image.open(D+'img/earth-water.png').convert('L').resize((4096,2048),Image.BICUBIC)).astype('f4')/255
if w0[1024,2048]<.5:w0=1-w0
def sam(la,lo):
    px=((lo+180)/360*4096-.5)%4096;py=np.clip((90-la)/180*2048-.5,0,2047);e=np.stack([mc(E[...,i],[py,px],order=1,mode='nearest') for i in range(3)],-1);t=mc(T,[py,px],order=1,mode='nearest');w=mc(w0,[py,px],order=1,mode='nearest');gy,gx=np.gradient(gf(t,.8));sh=np.clip(1+(-gx*.8-gy*.6)*16,.6,1.45);g=np.clip(e,0,1)**.80*sh[...,None]*1.22;sea=np.array([.05,.17,.29])+e*np.array([.35,.55,.65]);return np.clip(g*(1-w[...,None])+sea*w[...,None],0,1)
W,H=1280,800;sc=83*1.0;x,y=np.meshgrid((np.arange(W)+.5)/2,(np.arange(H)+.5)/2);lo=10+(x-300)/(math.pi/180*sc*1.02);la=np.degrees(2*np.arctan(np.exp((264-y)/sc))-math.pi/2);o=sam(la,lo);Image.fromarray((o*255).astype('u1')).save('fin/truesize_0.png')
# Greenland on its own local grid: x = degrees east of 41 W times cos(latitude), y = latitude
S=22;gw,gh=40*S,26*S;X,Y=np.meshgrid((np.arange(gw)+.5)/S-20,84-(np.arange(gh)+.5)/S);gl=np.clip(sam(Y,-41+X/np.cos(np.radians(Y)))*1.03,0,1);m=Image.new('L',(gw*2,gh*2));dr=ImageDraw.Draw(m)
for r in json.load(open('grl.json')):
    dr.polygon([(((p[0]+41)*math.cos(math.radians(p[1]))+20)*S*2,(84-p[1])*S*2) for p in r],fill=255)
m=m.resize((gw,gh),Image.LANCZOS);g=Image.fromarray((gl*255).astype('u1')).convert('RGBA');g.putalpha(m);g.save('fin/greenland.png')
# night ground
X,Y=np.meshgrid(np.linspace(0,640,960),np.linspace(0,400,600));n=fbm(X*.012+3,Y*.012,7);r=fbm(X*.05,Y*.05,6);h=n+.25*r;gy,gx=np.gradient(gf(h,1.));sh=np.clip(.9+(-gx-gy)*9,.4,1.6);sea=sm(.012,.004,np.abs(n-.47+(r-.5)*.03))*.8;c=np.array([.055,.075,.115])*sh[...,None]*(.7+.8*r[...,None]);c=c*(1-sea[...,None])+np.array([.012,.028,.055])*sea[...,None]
rn=np.random.default_rng(5);L=np.zeros((600,960));k=0
while k<900:
    a,b=rn.integers(0,600),rn.integers(0,960)
    if sea[a,b]<.2 and rn.random()<sm(.4,.62,fbm(np.array([b*.02]),np.array([a*.02]),4))[0]+.08:L[a,b]+=rn.random()**3*6;k+=1
v=gf(L,.7)*2.2+gf(L,3)*4;c=c+v[...,None]*np.array([1.,.72,.42])*.22;cl=sm(.52,.80,fbm(X*.010+20,Y*.016+4,7))[...,None]*.30;c=c*(1-cl)+np.array([.10,.13,.19])*cl;Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save('fin/gravity_0.png')
for i,(R,seed,ax) in enumerate(((58,3,.3),(47,8,-.5),(24,12,.9))):
    N=440;q=np.zeros((N,N));p=np.zeros((N,N));xx,yy=np.meshgrid(np.arange(N)-N/2,np.arange(N)-N/2);rr=np.hypot(xx,yy)/2;an=np.arctan2(yy,xx)+(fbm(xx*.02+seed,yy*.02,4)-.5)*.9;wob=1+.35*(fbm(np.cos(an)*1.5+seed,np.sin(an)*1.5,4)-.5)*2;d=rr/(R*wob);cx,sx=math.cos(ax),math.sin(ax);wq=(fbm(xx*.018+seed,yy*.018,4)-.5)*46;wv=(fbm(xx*.018+seed+40,yy*.018,4)-.5)*46;U=xx*cx+yy*sx+wq;V=-xx*sx+yy*cx+wv;st=((np.abs((U/7)%1-.5)>.41)|(np.abs((V/7)%1-.5)>.41));big=((np.abs((U/29)%1-.5)>.465)|(np.abs((V/29)%1-.5)>.465));rad=np.abs(((an+ax)/(2*math.pi)*7)%1-.5)*rr*.9<.62;pat=fbm(xx*.03+seed,yy*.03,5);dens=np.exp(-d*d*1.5)*sm(.38,.60,pat+.35*np.exp(-d*2))*1.5;g=np.random.default_rng(seed);z=g.random((N,N));q=dens*st*(z<.75)*(.35+z)+big*np.exp(-d*d*1.2)*.5*(.4+z)+rad*np.exp(-d*1.25)*.7*(rr<R*1.9);q+=np.exp(-(rr/(R*.26))**2)*.9*z;f=sm(R*1.85,R*1.2,rr)
    q=q*f;B=gf(q,.7)*1.0+gf(q,2.5)*.55+gf(q,9)*.55+gf(q,24)*.5;hot=np.clip(np.exp(-d*2.2)*1.1,0,1)[...,None];col=(np.array([1.,.60,.26])*(1-hot)+np.array([1.,.90,.74])*hot)*B[...,None]*1.05;o=np.clip(1-np.exp(-col*1.5),0,1);al=o.max(-1,keepdims=True);o=np.concatenate([np.where(al>.004,o/np.maximum(al,.004),0),np.clip((al-.008)*1.01,0,1)],-1);Image.fromarray((o*255).astype('u1'),'RGBA').save(f'fin/city_{i}.png')
