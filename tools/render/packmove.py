"""Cut the moving animals out of the 72-frame loop: small tiles, fewer frames for slow movers, tracked tiles for the trotting jackals."""
import numpy as np,io,base64,json,sys,math
from PIL import Image,ImageFilter
D='/home/claude/gx/';sh=lambda i:i.filter(ImageFilter.UnsharpMask(1.2,60,2));L=lambda n:Image.open(f'fin/sv{n}.png').convert('RGB')
F=[sh(L(f'3_{i:02d}')) for i in range(72)];A=np.stack([np.asarray(f).astype('i2') for f in F]);base=np.asarray(sh(L('0_00'))).astype('i2')
def uri(i,q):b=io.BytesIO();i.save(b,'WEBP',method=6,quality=q);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
mv=np.abs(A[::6]-A[0]).max(0).max(-1);from scipy import ndimage as nd
m=nd.binary_opening(nd.gaussian_filter((mv>34).astype('f4'),1.2)>.45);m[:215]=0
SEAM=345;out=dict(t=[])
# gazelles and leopard: fixed boxes round everything that moves above the jackals' path
g=m.copy();g[SEAM:]=0;lab,n=nd.label(nd.binary_dilation(g,iterations=7));B=[]
for s in nd.find_objects(lab):
    y0,y1,x0,x1=max(0,s[0].start-5),min(SEAM+6,s[0].stop+5),max(0,s[1].start-5),min(800,s[1].stop+5)
    if (y1-y0)*(x1-x0)>260:B.append([x0,y0,x1-x0,y1-y0])
cat=lambda b:b[0]+b[2]>645 and b[1]+b[3]>270
CB=[640,275,160,90];B=[b for b in B if not cat(b)];print(len(B),'gazelle tiles',sum(b[2]*b[3] for b in B),B)
def strip(boxes,frames,q):
    """pack tiles for each frame into one sheet"""
    w=sum(b[2] for b in boxes[0]) if False else None
def sheet(kind,box,fr,st,q=74):
    cols=max(1,min(len(fr),2400//box[2]));rows=math.ceil(len(fr)/cols);S=Image.new('RGB',(cols*box[2],rows*box[3]))
    for k,i in enumerate(fr):x,y=(box(i) if callable(box) else box)[:2];S.paste(F[i].crop((x,y,x+box[2],y+box[3])),(k%cols*box[2],k//cols*box[3]))
    out['t'].append(dict(b=box,n=len(fr),c=cols,s=st,u=uri(S,q)));return S.size
for b in B:sheet('g',b,list(range(0,72,3 if b[3]<44 else 2)),1)
sheet('c',CB,list(range(0,72,2)),3,78)
# jackals: tiles that follow each one
C,K,FV=np.array((0,-11.5,2.5)),np.array((0,12,1.15)),46;f=(K-C)/np.linalg.norm(K-C);rt=np.array([f[1],-f[0],0]);rt/=np.linalg.norm(rt);up=np.cross(rt,f)
def pj(p):q=np.array(p,float)-C;k=400/math.tan(math.radians(FV/2))/(q@f);return 400+(q@rt)*k,250-(q@up)*k
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))));JP=lambda u:(-4.9+9.6*u,-2.0-.95*sm(.2,2.2,-4.9+9.6*u))
W,H=176,114
PL=np.median(A[::3],axis=0).astype('i2')
for off in(0.,.86):
    P=[];S=Image.new('RGB',(13*W,6*H))
    for i in range(72):
        x,y=pj((*JP((i/72+off)%1),.42));x0=int(round(x-W/2));y0=min(484-H,int(round(y-H/2))+2);P.append([x0,y0]);S.paste(F[i].crop((x0,y0,x0+W,y0+H)),(i%13*W,i//13*H))
    out['t'].append(dict(b=[0,0,W,H],p=P,n=72,c=13,s=2,u=uri(S,64)))
x,y=pj((-2.55,-3.3,.45));b=[int(x-92),int(y-68),180,min(136,484-int(y-68))];sheet('j',b,list(range(72)),2,66);JB=b
# stills for each stage
def comp(*parts):
    o=base.copy()
    for (x,y,w,h) in parts:o[y:y+h,x:x+w]=A[0][y:y+h,x:x+w]
    return Image.fromarray(o.clip(0,255).astype('u1'))
gz=[(0,215,800,SEAM-215)];nocat=lambda im:im
def stage(n):
    o=base.copy()
    if n>0:
        o[215:SEAM]=A[0][215:SEAM]
        if n<3:o[CB[1]:SEAM,CB[0]:]=base[CB[1]:SEAM,CB[0]:]
    if n>1:x,y,w,h=JB;x=max(0,x);o[max(SEAM,y):y+h,x:x+w]=PL[max(SEAM,y):y+h,x:x+w]
    if n==2:o[SEAM:CB[1]+CB[3],CB[0]:]=base[SEAM:CB[1]+CB[3],CB[0]:]
    if n==3:o[SEAM:484,560:]=PL[SEAM:484,560:];x,y,w,h=CB;o[y:y+h,x:x+w]=PL[y:y+h,x:x+w]
    return Image.fromarray(o.clip(0,255).astype('u1'))
fs=[stage(n) for n in range(4)];mk=Image.open('fin/sv0_00_m.png').convert('RGB');q=np.asarray(mk).copy();q[...,2]=0;q[...,1]=np.asarray(Image.fromarray(q[...,1]).filter(ImageFilter.MinFilter(17)));mm=uri(Image.fromarray(q).resize((400,250),Image.BILINEAR),60)
out.update(f=[uri(i,84) for i in fs],m=[mm]*4);s='/* Leopard adapted from animaJS, MIT, (c) 2026 maxliebscher; gazelles and jackals from fur-loop, CC0. Full notices in CREDITS.md */\nPH.pyramid='+json.dumps(out)+';';open(D+'photos/pyramid.js','w').write(s);fs[3].resize((480,300),Image.LANCZOS).save(D+'art/thumbs/pyramid.webp',quality=84,method=6);print(len(s)//1024,'KB',[(t['b'],t['n'],len(t['u'])//1024) for t in out['t']])
S=Image.new('RGB',(1600,1000));[S.paste(i,((k%2)*800,k//2*500)) for k,i in enumerate(fs)];S.save('/home/claude/shots/st.jpg')
