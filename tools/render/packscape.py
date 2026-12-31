"""photos/scape.js (picture, simulated red and near-infrared bands, true cover) and photos/clues.js (seven close-ups)"""
import io,base64,json,numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import uniform_filter as UF
D='/home/claude/gx/';A=Image.open('fin/scape_0.png').convert('RGB');T=np.load('fin/scape_truth.npy')
def uri(i,**k):b=io.BytesIO();i.save(b,'WEBP',method=6,**k);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
sh=lambda i:i.filter(ImageFilter.UnsharpMask(1.1,50,2));bl=uri(Image.new('RGB',(16,10)),quality=60)
a=np.asarray(A.resize((320,200),Image.BOX)).astype('f4');l=a@np.array([.3,.59,.11],'f4');r=np.random.default_rng(11);ripe=np.clip((a[...,0]/(a[...,1]+1)-.78)/.32,0,1)
R=np.zeros(T.shape);N=np.zeros(T.shape)
for c,(rd,ni) in enumerate(((26,14),(28,92),(44,150),(116,90),(150,122))):
    m=T==c;t=np.clip(l/l[m].mean(),.3,1.7)
    if c==2:R_=44+ripe*66;N_=150-ripe*26;t=np.clip(l/(UF(l,9)+1),.6,1.3)
    else:R_,N_=rd,ni
    t=1+(t-1)*(.4 if c==0 else .8);R=np.where(m,R_*t,R);N=np.where(m,N_*t,N)
R=np.clip(R+r.normal(0,1,R.shape)*(5+.05*R),0,199);N=np.clip(N+r.normal(0,1,R.shape)*(5+.05*N),0,199)
im=Image.fromarray(np.stack([R,N,T*50],-1).astype('u1'));b=io.BytesIO();im.save(b,'WEBP',lossless=True,method=6);dt='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
F=sh(A.resize((960,600),Image.LANCZOS));s='PH.scape='+json.dumps(dict(f=[uri(F,quality=82)],m=[bl],s=[dt]))+';';open(D+'photos/scape.js','w').write(s);print('scape',len(s)//1024,'KB')
W=[(60,80,480),(420,690,480),(1120,140,480),(890,700,480),(290,480,480),(590,212,300),(290,140,300)];fr=[]
for x,y,w in W:fr.append(uri(sh(A.crop([int(q*1.5) for q in(x,y,x+w,y+w*.625)]).resize((800,500),Image.LANCZOS)),quality=80))
s='PH.clues='+json.dumps(dict(f=fr,m=[bl]*7,s=[uri(A.resize((288,180),Image.LANCZOS),quality=80)],d=[[x/1600,y/1000,w/1600,w*.625/1000] for x,y,w in W]))+';';open(D+'photos/clues.js','w').write(s);print('clues',len(s)//1024,'KB')
