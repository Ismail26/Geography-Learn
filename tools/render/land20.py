"""Wide views. The great rivers and mountains, rebuilt from real heights in metres (ITU-R P.1511-2 grid, 5 arc-minutes, about 9 km).
One stated vertical factor (VE) for every region. python land20.py W H SPP OUT relief:0 ..."""
import sys
A19=sys.argv[1:];sys.argv=['x']
from land7 import *
VE=float(os.environ.get('VE',6))
Z5=np.load('/home/claude/dem/topo5m.npy')
# lon0, lat0, km per scene unit, main rivers, snow line (m), peak (name, lat, lon, metres), range label, river label
K=111.2/92
RG=[(-62,-9,46*K,('Amazonas','Marañón','Ucayali','Solimões'),4700,(-9.12,-77.60),(-15.5,-70.5),(-3.2,-59.5)),
    (84,28.5,34*K,('Ganges','Brahmaputra','Yarlung','Indus'),5200,(27.988,86.925),(30.0,80.3),(25.5,84.5)),
    (-98,39.5,44*K,('Mississippi','Missouri','Ohio','Arkansas'),3300,(39.118,-106.445),(44.0,-109.8),(35.3,-90.1)),
    (31.5,14,44*K,('Nile','El Bahr el Azraq','El Bahr el Abyad','Abay','Bahr el Jebel','White Nile','Blue Nile'),9000,(13.24,38.37),(8.6,39.0),(20.5,30.4)),
    (17,46,27*K,('Danube','Donau','Dunaj','Duna','Dunărea','Dunav'),2500,(45.833,6.865),(47.0,11.0),(44.2,24.0)),
    (141,-28,38*K,('Murray','Darling'),2300,(-36.456,148.263),(-30.5,151.2),(-34.3,142.2))]
CR9=CR
def relief(v,**k):
    i=round(v*5) if v<=1 else int(v);lo0,la0,ku,mn,snl,pk,pr,pv=RG[i];s=Scene(el=32,az=-70,clouds=0,sunk=2.1,**k);X,Y=s.grid(-84,84,-54,100,1750,1600)
    q=ku/111.2;C=math.cos(math.radians(la0));LA=la0+(Y-YC)*q;LO=lo0+X*q/np.cos(np.radians(LA))
    P2=lambda la,lo:((lo-lo0)*math.cos(math.radians(la))/q,(la-la0)/q+YC)
    z=mc(Z5,[(90.125-LA)*12,(LO+180.125)*12],order=3,mode='nearest');z=np.maximum(z,0)
    # local relief in metres sets how strong the fine ridges may be, so flat land stays flat
    m=gf(z,9);sd=np.sqrt(np.maximum(gf(z*z,9)-m*m,0));r=rid(X*.42+i*7,Y*.42,8);n=fbm(X*.5+i*3,Y*.5,7)
    zz=z+np.clip(sd,0,900)*(r-.45)*.30;zz=np.maximum(zz,1)
    lw=np.asarray(Image.open(TG+'earth-water.png').convert('L')).astype('f4')/255;inv=lw[400,800]<.5
    def smp(a,o=3):
        a=a.astype('f4');H,W=a.shape;return mc(a,[np.clip((90-LA)/180*H-.5,0,H-1),((LO+180)/360*W-.5)%W],order=o,mode='nearest')
    w=smp(lw*255,1)/255.;w=1-w if inv else w;wt=sm(.42,.58,w+(fbm(X*.7,Y*.7,5)-.5)*.15)*(z<900)
    from PIL import ImageDraw
    lm=Image.new('L',(X.shape[1],X.shape[0]),0);dr=ImageDraw.Draw(lm)
    for nm,rk,mp in json.load(open('lake10.json')):
        for pg in mp:
            for t,rg in enumerate(pg):
                a=np.array([p[:2] for p in rg]);px=((a[:,0]-lo0+180)%360-180)*np.cos(np.radians(a[:,1]))/q;py=(a[:,1]-la0)/q+YC
                if (np.abs(px)<84).any() and ((py>-54)&(py<100)).any() and np.abs(px).max()<400:dr.polygon([(float((u+84)/168*1749),float((w_+54)/154*1599)) for u,w_ in zip(px,py)],fill=0 if t else 255)
    lk=gf(np.asarray(lm).astype('f4')/255,.8)>.5
    h=zz/1000/ku*VE
    P=[];main=[]
    for nm,rk,p in json.load(open('riv10.json')):
        if rk>5 and nm not in mn:continue
        a=np.array(p);px=((a[:,0]-lo0+180)%360-180)*np.cos(np.radians(a[:,1]))/q;py=(a[:,1]-la0)/q+YC
        if ((np.abs(px)<90)&(py>-60)&(py<106)).any():
            g=nm in mn;L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(px),np.diff(py)))]);t=np.linspace(0,1,max(2,int(L[-1]*5)+2));L/=max(L[-1],1e-6);P.append(np.stack([np.interp(t,L,px),np.interp(t,L,py),np.full(len(t),.27 if g else .12)],1))
            if g:main.append(np.stack([px,py],1).tolist())
    P=np.concatenate(P);d,ix=cKDTree(P[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1));d=d.reshape(X.shape)+(fbm(X*1.6,Y*1.6,3)-.5)*.05;rw=P[ix,2].reshape(X.shape);rv=sm(rw*1.1,rw*.75,d)*(1-wt)*(1-lk);h=np.where(lk,gf(h,6)*.97,h)
    h=h*(1-.45*np.exp(-(d/(rw*2.2+.35))**2)*sm(0,.3,h));h=np.maximum(h,.03)*(1-wt)
    # colour: broad tones from the Blue Marble picture, detail from height and slope
    E=np.asarray(Image.open(TG+'earth-blue-marble.jpg').convert('RGB'));col=np.stack([smp(E[...,c]) for c in range(3)],-1);col=lin(np.clip(col,0,255));lu=col.mean(-1,keepdims=True);lb=gf(lu[...,0],25)[...,None];col=np.clip(lu+(col-lu)*1.2,0,1);col=col*(.55+.45*np.clip(lb/np.maximum(lu,.01),.3,1.6))*1.75
    col=col*(.86+.28*fbm(X*.9,Y*.9,6)[...,None])
    gy,gx=np.gradient(zz);sl=np.hypot(gx,gy)/(ku*96)*ku/9;hi=sm(1200,3200,zz)
    col=bl(col,rock(X,Y,h,0,(146,130,112),(98,88,80)),sm(.10,.34,sl)*(.12+.30*hi)*(1-wt));col=col*(1-.30*sm(.2,-.25,(zz-gf(zz,14))/np.maximum(sd,60))[...,None]*sm(60,300,sd)[...,None])
    sn=sm(snl-350,snl+350,zz+(n-.5)*700)*sm(.62,.25,sl)*sm(200,500,sd+zz*.05);col=bl(col,np.array([.86,.89,.94]),sn)
    sea=lin((12,52,92))*(.85+.4*fbm(X*.08,Y*.08,5)[...,None]);sea=bl(sea,lin((36,104,128)),sm(.02,.45,gf(1-wt,6))*.55);col=bl(col,sea,wt);col=np.where(lk[...,None],lin((22,72,112))[None,None],col);col=bl(col,lin((36,104,158)),rv*.92)
    s.land(h,col,rough=np.where((wt>.5)|lk,.34,np.where(rv>.5,.3,.92)),fine=2.2,bump=.35)
    s.cam(*CR9);s.RK=dict(mist=(90,300),hazemax=.16,ex=.52)
    def hz(x,y):return float(h[int(np.clip((y+54)/154*1599,0,1599)),int(np.clip((x+84)/168*1749,0,1749))])
    def pt(p,top=0):
        x,y=P2(*p)
        if top:
            m=(np.hypot(X-x,Y-y)<1.6);j=np.argmax(np.where(m,h,-1));x,y=float(X.flat[j]),float(Y.flat[j])
        return[x,y,hz(x,y)]
    # a straight section through the peak, real metres every ~9 km, for the true-scale line
    x,y=P2(*pk);dx=np.linspace(-60,60,121) if i!=1 else np.linspace(-60,60,121);ns=i==1 or i==4
    LAp=la0+((y+dx if ns else np.full(121,y))-YC)*q;LOp=lo0+(np.full(121,x) if ns else x+dx)*q/np.cos(np.radians(LAp));pf=mc(Z5,[(90.125-LAp)*12,(LOp+180.125)*12],order=1,mode='nearest')
    s.js=dict(main=[[[a,b,hz(a,b)+.1] for a,b in p] for p in main],pts=[pt(pr),pt(pv)],peak=pt(pk,1),prof=[int(max(0,t)) for t in pf],km=120*ku,ns=int(ns),zmax=float(z.max()),ku=ku);print(i,'grid max m',z.max(),'units',h.max(),flush=True);return s
if __name__=='__main__':
    W_,H_2,SP,OUT=int(A19[0]),int(A19[1]),int(A19[2]),A19[3]
    for a in A19[4:]:
        n_,v_=a.split(':');q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(f'{OUT}/{n_}_{v_}',**q.RK);json.dump(q.js,open(f'{OUT}/{n_}_{v_}.json','w'))
