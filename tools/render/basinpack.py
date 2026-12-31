"""Tints each outlet's basin on the rendered landscape and exports outlets, areas and raindrop paths in stage units."""
import numpy as np,json,math
from PIL import Image
from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf
import sys
O=sys.argv[1] if len(sys.argv)>1 else 'fin'
d=np.load('basin.npz');h=d['h'];to=d['to'];A=d['A'];o=d['o'];ox=d['ox'];ny,nx=h.shape;n=h.size;ZS=.46;hs=gf(h,.95)*ZS+.35
up={}
for k in np.where(A>60)[0]:
    if to[k]>=0 and not ox[k]:up.setdefault(int(to[k]),[]).append(int(k))
main=[int(np.argmax(np.where(ox,A,0)))]
while main[-1] in up:main.append(max(up[main[-1]],key=lambda q:A[q]))
C,K,F=(0,-44,43),(0,36,1.5),50
f=np.array(K,float)-C;f/=np.linalg.norm(f);rt=np.array([f[1],-f[0],0]);rt/=np.linalg.norm(rt);u=np.cross(rt,f)
def pj(p):q=np.asarray(p,float)-C;k=320/math.tan(math.radians(F/2))/(q@f);return np.stack([320+(q@rt)*k,200-(q@u)*k],-1)
def xyz(k):k=np.asarray(k);i,j=k%nx,k//nx;return np.stack([i/(nx-1)*110-55,j/(ny-1)*100,hs.ravel()[k]],-1)
P=np.load(O+'/basin_0_pos.npz');X,Y=P['X'],P['Y'];im=np.asarray(Image.open(O+'/basin_0.png').convert('RGB')).astype('f4')/255;H,W=X.shape
gi,gj=(X+55)/110*(nx-1),Y/100*(ny-1);sky=(np.abs(X)+np.abs(Y)+np.abs(P['Z']))<1e-6
if im.shape[:2]!=X.shape:raise SystemExit('size')
rng=np.random.default_rng(3);D=dict(o=[],p=[]);N=9
nl=int(((h>0)&~ox.reshape(ny,nx)).sum());TG=[None,.425,.36,.30,.155,.12,.09,.06,.035];mA=np.array([A[k] for k in main])/n
sea=mc((h<=0).astype(float),[gj,gi],order=1,mode='nearest')>.5
for i in range(N):
    m=main[2] if i==0 else main[int(np.argmin(np.abs(mA-TG[i])))];ib=np.zeros(n,bool);ib[m]=1
    for k in o:
        if to[k]>=0 and ib[to[k]]:ib[k]=1
    M=gf(ib.reshape(ny,nx).astype(float),1.1);a=mc(M,[gj,gi],order=1,mode='nearest');a=np.where(sky|sea,0,a);t=np.clip((a-.40)/.2,0,1);t=gf(t,.6);ed=np.exp(-((a-.5)/.16)**2)*(~sky);gy,gx=np.gradient(gf(t,1.2));e=np.clip(np.hypot(gx,gy)*5.5,0,1)
    lum=im@np.array([.3,.59,.11]);blue=np.clip((im[...,2]-im[...,0]-.12)/.2,0,1)
    g=np.stack([lum*1.35+.10,lum*1.06+.05,lum*.38],-1);ins=im*(1-.50*(1-blue[...,None]))+g*.50*(1-blue[...,None]);gr=lum[...,None]*np.array([.92,.96,1.0]);out=(im*.62+gr*.38)*.80;out=np.where(sky[...,None]|sea[...,None],im,out);r=out*(1-t[...,None])+ins*t[...,None];r=r*(1-e[...,None])+np.array([1.,.90,.42])*e[...,None]
    Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(f'{O}/basinf_{i}.png')
    D['o'].append([round(float(q),1) for q in pj(xyz(m))]+[round(float(A[m]/nl*100),1)]);L=[];cells=np.where(ib)[0]
    for k in rng.choice(cells,400):
        q=[int(k)]
        while q[-1]!=m and len(q)<2000:q.append(int(to[q[-1]]))
        if len(q)<6:continue
        p=pj(xyz(q));
        if not(4<p[0,0]<636 and 4<p[0,1]<396):continue
        w=np.pad(p,((3,3),(0,0)),mode='edge');p=np.stack([np.convolve(w[:,c],np.ones(7)/7,'valid') for c in(0,1)],1);s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))]);c=max(3,min(22,int(s[-1]/9)+2));t_=np.linspace(0,s[-1],c);L.append([int(round(z)) for z in np.stack([np.interp(t_,s,p[:,0]),np.interp(t_,s,p[:,1])],1).ravel()])
        if len(L)>=64:break
    D['p'].append(L)
print([a[2] for a in D['o']],len(json.dumps(D))//1024,'KB');json.dump(D,open(O+'/basin.json','w'),separators=(',',':'))
