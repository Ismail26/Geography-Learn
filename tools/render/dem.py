"""A river basin landscape carved by the stream-power law, with D8 drainage, for the river basins topic. Writes basin.npz"""
import numpy as np,numba as nb,heapq,sys
from sat import fbm
NX,NY=440,400;L=110.;dx=L/(NX-1)
x=np.linspace(-55,55,NX);y=np.linspace(0,100,NY);X,Y=np.meshgrid(x,y);dy=100/(NY-1)
@nb.njit(cache=True)
def flood(h,ox):
    ny,nx=h.shape;n=ny*nx;H=h.ravel().copy();to=np.full(n,-1);seen=np.zeros(n,nb.b1);order=np.empty(n,nb.i8);c=0;hp=[(0.,0)];hp.pop()
    for k in range(n):
        if ox[k]:heapq.heappush(hp,(H[k],k));seen[k]=True
    while hp:
        p,k=heapq.heappop(hp);order[c]=k;c+=1;i=k%nx;j=k//nx
        for a in(-1,0,1):
            for b in(-1,0,1):
                I=i+a;J=j+b
                if (a or b) and 0<=I<nx and 0<=J<ny:
                    q=J*nx+I
                    if not seen[q]:
                        seen[q]=True;to[q]=k;H[q]=max(H[q],p+1e-4);heapq.heappush(hp,(H[q],q))
    # steepest descent where a real downhill neighbour exists
    for k in range(n):
        if ox[k]:continue
        i=k%nx;j=k//nx;best=0.;t=to[k]
        for a in(-1,0,1):
            for b in(-1,0,1):
                I=i+a;J=j+b
                if (a or b) and 0<=I<nx and 0<=J<ny:
                    q=J*nx+I;s=(H[k]-H[q])/(1.41421 if a and b else 1.)
                    if s>best:best=s;t=q
        to[k]=t
    return H,to,order[:c]
@nb.njit(cache=True)
def step(h,ox,K,U,dt,dx):
    H,to,o=flood(h,ox);o=np.argsort(H,kind='mergesort');n=len(H);A=np.ones(n)
    for q in range(n-1,-1,-1):
        k=o[q]
        if to[k]>=0 and not ox[k]:A[to[k]]+=A[k]
    nx=h.shape[1];z=h.ravel().copy()
    for q in range(n):
        k=o[q]
        if ox[k]:continue
        t=to[k];d=dx*(1.41421 if (abs(t-k)!=1 and abs(t-k)!=nx) else 1.);f=K[k]*np.sqrt(A[k])*dt/d;z[k]=(z[k]+U[k]*dt+f*z[t])/(1+f)
    return z.reshape(h.shape),A
def diffuse(h,k):
    p=np.pad(h,1,mode='edge');return h+k*(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2]-4*h)
coast=6+5*(fbm(X*.05+3,Y*0+4,5)-.5)*2+3*np.sin(X*.06);ox=((Y<coast)).ravel()
h=np.where(Y<coast,0,.3+(fbm(X*.05,Y*.05,6)-.2)*2+(Y-coast)*.02)
U=np.clip((Y-coast)/60,0.06,1.)*(.55+.9*fbm(X*.03+7,Y*.03+2,4));K=.030*(.6+.9*fbm(X*.09+5,Y*.09,5))
for i in range(260):
    h,A=step(h,ox,K.ravel(),U.ravel()*.14,1.,dx)
    h=np.where(Y<coast,0,diffuse(h,.035 if i<250 else .05))
H,to,o=flood(h,ox);o=np.argsort(H,kind='mergesort');n=len(H);A=np.ones(n)
for q in range(n-1,-1,-1):
    k=o[q]
    if to[k]>=0 and not ox[k]:A[to[k]]+=A[k]
print('relief',h.max(),'top mouths',np.sort(A[ox])[-6:]/n)
np.savez('basin.npz',h=h,to=to,A=A,o=o,ox=ox,coast=coast)
from PIL import Image
gy,gx=np.gradient(h);sh=np.clip(.6-gx*1.1+gy*.6,0,1.2);im=np.stack([sh*.8,sh*.9,sh*.6],-1);im[A.reshape(h.shape)>250]=(.1,.4,.9);Image.fromarray((np.clip(im,0,1)*255).astype('u1')[::-1]).resize((1100,1000)).save('p2.jpg')
