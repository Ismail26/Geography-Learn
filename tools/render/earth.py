"""Earth day texture and a cloud map for the turning globe: real satellite clouds, with the rising and sinking belts strengthened."""
from sat import *
E=Image.open(D+'img/earth-blue-marble.jpg').convert('RGB').resize((2048,1024),Image.LANCZOS);e=np.asarray(E).astype('f4')/255
T=np.asarray(Image.open(D+'img/earth-topology.png').convert('L').resize((2048,1024),Image.LANCZOS)).astype('f4')/255
w=np.asarray(Image.open(D+'img/earth-water.png').convert('L').resize((2048,1024),Image.LANCZOS)).astype('f4')/255
if w[512,1024]<.5:w=1-w   # 0N 0E is ocean
gy,gx=np.gradient(gf(T,.7));sh=np.clip(1+(-gx*.8-gy*.6)*7,.65,1.4)
e=np.clip(e,0,1)**.84;land=e*sh[...,None]*1.28;sea=np.array([.012,.055,.135])+e*np.array([.22,.32,.40]);g=land*(1-w[...,None])+sea*w[...,None]
Image.fromarray((np.clip(g,0,1)*255).astype('u1')).save('fin/earth.png')
C=Image.open('/home/claude/dl/x_three-globe-2.45.7/package/example/clouds/clouds.png');print(C.size,C.mode)
C=C.convert('RGBA');A=np.asarray(C.getchannel('A')).astype('f4')/255*(np.asarray(C.convert('L')).astype('f4')/255 if np.asarray(C.convert('L')).std()>8 else 1);a=np.asarray(Image.fromarray(A).resize((2048,1024),Image.LANCZOS))
lat=(90-(np.arange(1024)+.5)/1024*180)[:,None];lon=((np.arange(2048)+.5)/2048*360-180)[None];X=np.cos(np.radians(lon))*np.cos(np.radians(lat));Y=np.sin(np.radians(lon))*np.cos(np.radians(lat));Z=np.sin(np.radians(lat))*np.ones_like(lon)
L2=lon+180;LA=lat+90+0*lon;n=fbm(L2*.16,LA*.22,7,.58);n2=fbm(L2*.62+9,LA*.75,6,.6);m=fbm(X*2.6+30,Y*2.6+Z+30,4)
it=np.exp(-((lat-5-6*(m-.5)*2)/5.5)**2);cl=sm(.585,.80,n*.66+n2*.40+it*.07)*sm(.15,.6,it)
sub=np.maximum(np.exp(-((lat-23)/9)**2),np.exp(-((lat+22)/9)**2));st=np.maximum(np.exp(-((lat-56)/11)**2),np.exp(-((lat+57)/11)**2))
o=np.clip(np.clip(a,0,1)**.9*(1-.62*sub+.35*st),0,1);o=np.maximum(o,cl*.95);print(o.mean())
Image.fromarray((np.stack([o,w,np.clip(np.clip(a,0,1)**.9*(1-.62*sub+.35*st)*(1-.55*np.exp(-((lat-4)/9)**2)),0,1)],-1)*255).astype('u1')).save('fin/earth_m.png')
