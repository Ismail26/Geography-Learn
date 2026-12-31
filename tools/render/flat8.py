"""Night lights, Robinson base maps and the British Isles from above."""
from flat7 import sam
from sat import *
from PIL import ImageDraw
import json,math
N=np.asarray(Image.open(D+'img/earth-night.jpg').convert('RGB')).astype('f4')/255;l=np.clip(N[...,0]*1.1+N[...,1]*.8-N[...,2]*1.15-.03,0,1)*1.9;l=np.clip(l,0,1)**.8;L4=l
s=np.asarray(Image.fromarray((l*255).astype('u1')).resize((2048,1024),Image.LANCZOS)).astype('f4')/255;s=np.clip(s*1.25+gf(s,1.6)*.6,0,1);Image.fromarray((np.stack([s]*3,-1)*255).astype('u1')).save('fin/lights.png');print('lights',s.mean())
R=np.array(json.load(open('rob.json')));W,H=1280,800;x,y=np.meshgrid((np.arange(W)+.5)/2,(np.arange(H)+.5)/2);la=np.interp(y,R[:,1],90-np.arange(181.));hw=np.interp(y,R[:,1],R[:,2]-R[:,0]);lo=(x-320)/hw*180;inn=(np.abs(lo)<=180)&(y>=R[0,1])&(y<=R[-1,1]);m=gf(inn.astype(float),.8)[...,None]
o=sam(la,np.clip(lo,-179.99,179.99));lum=(o@np.array([.3,.55,.15]))[...,None];wt=mc(1-0*L4,[np.zeros_like(la),np.zeros_like(la)],order=0);d=(lum*.55+o*.45)*.86+.05;bg=np.array([.035,.10,.13]);Image.fromarray((np.clip(d*m+bg*(1-m),0,1)*255).astype('u1')).save('fin/thematic_0.png')
q=mc(L4,[np.clip((90-la)/180*2048-.5,0,2047),((lo+180)/360*4096-.5)%4096],order=1);q=np.clip(q*1.5,0,1);q=q+gf(q,1.2)*.8+gf(q,5)*.55;n=o*np.array([.10,.15,.27])*.85+q[...,None]*np.array([1.,.80,.46]);n=1-np.exp(-n*1.5);Image.fromarray((np.clip(n*m+np.array([.012,.02,.035])*(1-m),0,1)*255).astype('u1')).save('fin/thematic_1.png')
# British Isles: X=232+(lo+4.6)*31, Y=206-(la-54.9)*53 on the stage
S=2;x,y=np.meshgrid((np.arange(W)+.5)/2,(np.arange(H)+.5)/2);lo=(x-232)/31-4.6;la=54.9-(y-206)/53;im=Image.new('L',(W*2,H*2));dr=ImageDraw.Draw(im)
for C in json.load(open('uk.json')):
    for r in C or []:dr.polygon([((232+(p[0]+4.6)*31)*4,(206-(p[1]-54.9)*53)*4) for p in r],fill=255)
a=np.asarray(im.resize((W,H),Image.LANCZOS)).astype('f4')/255;wx=(fbm(x*.16,y*.16,5)-.5)*3.2;wy=(fbm(x*.16+40,y*.16,5)-.5)*3.2;a=mc(gf(a,.6),[np.clip(y*2-.5+wy,0,H-1),np.clip(x*2-.5+wx,0,W-1)],order=1);land=sm(.42,.58,a)
E=np.asarray(Image.open(D+'img/earth-blue-marble.jpg').convert('RGB')).astype('f4')/255;T=np.asarray(Image.open(D+'img/earth-topology.png').convert('L')).astype('f4')/255;px=(lo+180)/360*4096-.5;py=(90-la)/180*2048-.5;c=np.stack([mc(E[...,i],[py,px],order=3) for i in range(3)],-1);sea=((c[...,2]>c[...,1]*1.05))[...,None];g=np.where(sea,np.array([.17,.21,.09]),c);g=np.stack([gf(g[...,i],3) for i in range(3)],-1)
t=mc(T,[(90-la)/180*1024-.5,(lo+180)/360*2048-.5],order=3);f1=fbm(x*.10,y*.10,7);rd=1-np.abs(2*fbm(x*.05+9,y*.05,6)-1);h=t*9*(.5+rd)+f1*.16;gy,gx=np.gradient(gf(h,.8));sh=np.clip(1+(-gx*.8-gy*.6)*5.5,.62,1.4);g=np.clip(g,0,1)**.82*1.45*sh[...,None]*(.80+.42*fbm(x*.32,y*.32,5)[...,None]);mo=sm(.05,.13,t*(.6+.8*f1))[...,None];g=g*(1-mo*.6)+np.array([.36,.31,.22])*sh[...,None]*mo*.6
dist=gf(land,14)*1.0+gf(land,4)*.6;se=np.array([.035,.17,.28])*(.92+.2*fbm(x*.03,y*.03,5)[...,None])+np.clip(dist,0,1)[...,None]*np.array([.06,.24,.25]);lm=g.mean(-1,keepdims=True);g=lm+(g-lm)*.72;o=g*land[...,None]+se*(1-land[...,None]);cd=sm(.60,.86,fbm(x*.012+4,y*.022,7))[...,None]*.40;o=o*(1-cd)+.95*cd;Image.fromarray((np.clip(o,0,1)*255).astype('u1')).save('fin/generalise_0.png')
