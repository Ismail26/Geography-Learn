import sys,io,base64,json,os,numpy as np
from PIL import Image,ImageFilter
V=['0','0.1667','0.3333','0.5','0.6667','0.8333','1'];D='/home/claude/gx/';os.makedirs(D+'photos',exist_ok=True)
DEF=dict(volcano=6,valley=4,meander=3,delta=4,glacier=4,coast=3,dunes=5,dam=5,sealevel=1,deforest=5,biomes=6,watercycle=0,citygrow=4,subduct=6,rift=4,transform=5,quake=3,fold=6,karst=6,hurricane=5,clouds=4,front=3,rainshadow=0,layers=4,seasons=9,greenhouse=2,cells=0,pressure=0,sunangle=2,enso=0,tides=5,aquifer=4,basin=1,relief2=1,themes=0,flood=4,hydrograph=10,waterbudget=3,altimeter=1,moisture=0,watercolour=5,scale=0,contour=7,pyramid=3,succession=4,islands=0,soil=0,carbon=3,fire=3,penetrate=0,insar=0,waveform=0,relief=4,radar=3,rshadow=0,lidar=0,daynight=2,heat=2,models=1,centralplace=0,vonthunen=1,diffusion=0,energy=0,sig=0,surface=2,thermal=0,ndvi=2,rededge=4,leafwater=0,wave=1,radiance=1,insitu=1,topo=0)
def uri(i,**k):b=io.BytesIO();i.save(b,'WEBP',method=6,**k);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
for n in sys.argv[1:]:
    F=[];M=[]
    Q5=['0','0.25','0.5','0.75','1'];W=dict(wave=['germ_0','microbe_0','hair_0','apple_0'],radiance=['0','0.5','1'],insitu=['0','1'],topo=['0','1'],energy=['0'],sig=['0'],surface=Q5,thermal=['0'],ndvi=Q5,rededge=Q5,leafwater=Q5,penetrate=['0'],insar=['0'],waveform=['0'],relief=['0','0.25','0.5','0.75','1'],radar=['0','0.3333','0.6667','1'],rshadow=['0'],lidar=['0','1'],daynight=['0','0.25','0.5','0.75','1'],heat=['0','0.25','0.5','0.75','1'],models=['0','0.5','1'],centralplace=['0'],vonthunen=['0','0.25','0.5','0.75','1'],diffusion=['0'],pyramid=['0','0.3333','0.6667','1'],succession=['0','8','20','32','45','60','75','92','110','130','150'],islands=['0'],soil=['0'],carbon=['0','0.3333','0.6667','1'],moisture=['0','0.2','0.4','0.6','0.8','1'],scale=['0'],contour=[str(round(i/24,4)) if i%24 else str(i//24) for i in range(25)],relief2=['0','0.2','0.4','0.6','0.8','1'],themes=['0'],hydrograph=[str(a*10+b) for a in range(4) for b in range(4)],waterbudget=['0','0.3333','0.6667','1'],tides=['0','0.125','0.25','0.375','0.5','0.625','0.75','0.875','1'],basin=[str(i) for i in range(9)],watercycle=['0'],rainshadow=['0'],seasons=['0','0.0833','0.1667','0.25','0.3333','0.4167','0.5','0.5833','0.6667','0.75','0.8333','0.9167'],greenhouse=['0','0.25','0.5','0.75','1'],cells=['x'],pressure=['0','1'],layers=['0','1','z12','z22','z35','z50','z70','z90','z120'],deforest=['0','0.5','0.6667','0.8333','1']).get(n,V);DEF['deforest']=3
    if n=='lights':s='PH.lights='+json.dumps(dict(n=[uri(Image.open('fin/lights.png').convert('RGB'),quality=80)]))+';';open(D+'photos/lights.js','w').write(s);print(n,len(s)//1024,'KB');continue
    if n=='airtop':s='PH.airtop='+json.dumps(dict(s=uri(Image.open('fin/air_1.png').convert('RGB').resize((800,500),Image.LANCZOS),quality=80)))+';';open(D+'photos/airtop.js','w').write(s);print(n,len(s)//1024,'KB');continue
    if n in('thematic','generalise'):
        ff=[f'fin/{n}_{i}.png' for i in range(2 if n=='thematic' else 1)];b_=uri(Image.new('RGB',(16,10)),quality=60);s='PH.'+n+'='+json.dumps(dict(f=[uri(Image.open(q).convert('RGB'),quality=84) for q in ff],m=[b_]*len(ff)))+';';open(D+f'photos/{n}.js','w').write(s);print(n,len(s)//1024,'KB');continue
    if n=='town':s='PH.town='+json.dumps(dict(f=[uri(Image.open(f'fin/town_{q}.png').convert('RGB').filter(ImageFilter.UnsharpMask(1.2,50,2)),quality=80) for q in(0,1)],m=[uri(Image.open(f'fin/town_{q}_m.png').convert('RGB').resize((400,250),Image.BILINEAR),quality=70) for q in(0,1)],d=json.load(open('fin/town_0.json'))))+';';open(D+'photos/town.js','w').write(s);print(n,len(s)//1024,'KB');continue
    if n=='crafts':
        for q,k in((0,'optical'),(1,'radar')):
            i=Image.open(f'fin/craft_{q}.png');i=i.crop(i.getbbox());i.thumbnail((460,400),Image.LANCZOS);i.save(D+f'art/sat{k}.webp',quality=88,method=6);print(k,i.size)
        continue
    if n=='voyage':s='PH.voyage='+json.dumps(dict(s=[uri(Image.open(f'fin/cross_{q}.png').convert('RGB'),quality=84) for q in('0','0.3333','0.6667','1')]))+';';open(D+'photos/voyage.js','w').write(s);print(n,len(s)//1024,'KB');continue
    if n=='change':
        A_,B_=[Image.open(f'fin/chg_{i}.png').convert('RGB') for i in(0,1)];z=lambda q:np.asarray(q.resize((160,100),Image.BOX)).astype('f4');a_,b_=z(A_),z(B_);ix=lambda q:(2*q[...,1]-q[...,0]-q[...,2])/(q.sum(-1)+30);from scipy.ndimage import gaussian_filter as GF;dd=GF(np.abs(ix(a_)-ix(b_))*330,.7);print('flag',[(t,round(float((dd>4+t*92).mean()),3)) for t in(0,.2,.4,.6,.8,1)]);sh=lambda i:i.filter(ImageFilter.UnsharpMask(1.2,60,2));s='PH.change='+json.dumps(dict(f=[uri(sh(B_),quality=83)],m=[uri(Image.new('RGB',(16,10)),quality=60)],b=uri(sh(A_).resize((480,300),Image.LANCZOS),quality=80),d=dict(w=160,h=100,q=base64.b64encode(np.clip(dd,0,255).astype('u1').tobytes()).decode())))+';';open(D+'photos/change.js','w').write(s);print(n,len(s)//1024,'KB');continue
    if n in('truesize','gravity'):
        ims=lambda f,**k:uri(Image.open(f),**k);X_=dict(f=[uri(Image.open(f'fin/{n}_0.png').convert('RGB'),quality=84)],m=[uri(Image.new('RGB',(16,10)),quality=60)],s=ims('fin/greenland.png',quality=84) if n=='truesize' else [ims(f'fin/city_{i}.png',quality=80) for i in range(3)]);s='PH.'+n+'='+json.dumps(X_)+';';open(D+f'photos/{n}.js','w').write(s);print(n,len(s)//1024,'KB');continue
    if n in('cells','pressure'):
        for v in W:
            q=dict(cells='earth',pressure=f'pressure_{v}')[n];F.append(uri(Image.open(f'fin/{q}.png').convert('RGB'),quality=84));M.append(uri(Image.open(f'fin/{q}_m.png').convert('RGB'),quality=80))
        s='PH.'+n+'='+json.dumps(dict(f=F,m=M))+';';open(D+f'photos/{n}.js','w').write(s);print(n,len(s)//1024,'KB');continue
    if n=='wave':
        for q in W:os.path.exists(f'fin/wave_{q}.png') or (os.symlink(f'{q}.png',f'fin/wave_{q}.png'),os.symlink(f'{q}_m.png',f'fin/wave_{q}_m.png'))
    for j,v in enumerate(W):
        pre=dict(radiance='beach',insitu='spec',topo='hills',energy='journey',sig='trio',surface='mirror',thermal='ball',ndvi='crop',rededge='leafg',leafwater='leafd',penetrate='canopy',insar='volc',waveform='onetree',relief='lean',daynight='tnight',radar='target',rshadow='peak',lidar='wood',heat='hot',models='cityz',centralplace='central',vonthunen='rings',diffusion='spread',pyramid='savanna',succession='succ',islands='isles',soil='pit',carbon='carb',fire='burn',seasons='season',sunangle='sunang',tides='tide',basin='basinf',relief2='relief',themes='lagos',hydrograph='hydro',waterbudget='budget',altimeter='lake',moisture='soil',watercolour='rivcol',scale='air').get(n,n)
        i=Image.open(f'fin/{pre}_{v}.png').convert('RGB');mp='fin/basin_0_m.png' if n=='basin' else f'fin/{pre}_{v}_m.png';m=Image.open(mp).convert('RGB') if os.path.exists(mp) else Image.new('RGB',i.size);a=np.asarray(i).astype('f4')/255;q=np.asarray(m).copy();q[...,2]=0
        if n in('radiance','insitu','wave'):q[...]=0
        if n in('rededge','leafwater'):lm=q[...,0]>127;q[...]=0
        if n=='leafwater':g=a@np.array([.3,.59,.11]);k_=float(v);bn=.30+.22*k_;g=np.where(lm,np.clip(g/g[lm].mean(),.35,1.7)*(.10+.36*k_)/.62,g/g[~lm].mean()*bn*.55);X_s=locals().setdefault('LS',{});X_s[v]=uri(Image.fromarray((np.clip(g,0,1)**.8*255).astype('u1')).convert('RGB').crop((20,0,320,500)).resize((180,300),Image.LANCZOS),quality=80)
        if n=='daynight' and j>1:o=np.asarray(Image.open('fin/tnight_0.png').convert('RGB')).astype('f4')/255;o=o**1.25;a=np.clip(o*np.array([(.36,.40,.58),(.085,.11,.20),(.022,.030,.060)][j-2])+a*(.95,1.,.9)[j-2],0,1).astype('f4')
        if n=='volcano':
            r,g,b=a[...,0],a[...,1],a[...,2];l=np.clip((r-g-.10)/.12,0,1)*np.clip((r-.45)/.2,0,1)*(q[...,1]<128);k=np.clip((r-.5)/.5,0,1);t=np.stack([np.clip(r*1.05,0,1),.10+.72*np.clip((g-.25)/.6,0,1)**1.35,.02+.22*np.clip((b-.45)/.5,0,1)**2],-1);e=np.asarray(Image.fromarray((l*255).astype('u1')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))).astype('f4')/255*(r>g+.03);a=a*(1-e[...,None])+t*e[...,None];glow=np.asarray(Image.fromarray((l*255).astype('u1')).filter(ImageFilter.GaussianBlur(9))).astype('f4')/255;a=np.clip(a+glow[...,None]*np.array([.34,.10,.0])*.8,0,1);q[...,2]=(l*255).astype('u1')
        if n in('subduct','rift'):
            r,g,b=a[...,0],a[...,1],a[...,2];l=np.clip((r-.80)/.10,0,1)*np.clip((r-b-.18)/.12,0,1)*np.clip((g-.40)/.10,0,1)*np.clip((.86-b)/.1,0,1)*(q[...,1]<128);y=np.arange(a.shape[0])[:,None]/a.shape[0];l=l*(y>(.17 if n=='subduct' else .33));e=np.asarray(Image.fromarray((l*255).astype('u1')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1))).astype('f4')/255;k=np.clip((g-.42)/.35,0,1);t=np.stack([np.ones_like(r),.36+.44*k,.05+.16*k*k],-1);a=a*(1-e[...,None])+t*e[...,None];q[...,2]=(e*200).astype('u1')
        if n=='watercolour':
            k_=float(v);w_=(q[...,0]>127)[...,None]*min(1,k_*1.5);l_=(a@np.array([.3,.59,.11]))[...,None];mud=np.clip((l_*.55+a*.45)*np.array([1.0,.90,.66])*.90,0,1);a=a*(1-w_)+mud*w_
        if n in('deforest','biomes','meander'):a=a**.86
        q[...,1]=np.asarray(Image.fromarray(q[...,1]).filter(ImageFilter.MinFilter(5 if n in('clouds','front') else 17)))
        i=Image.fromarray((a*255).astype('u1'));big=i.width>800;i=(i.resize((1080,675),Image.LANCZOS) if big else i).filter(ImageFilter.UnsharpMask(1.2,45 if big else 60,2));F.append(uri(i,quality=75 if big else 70 if n=='ndvi' else 74 if n in('basin','hydrograph','contour') else 83));M.append(uri(Image.fromarray(q).resize((400,250),Image.BILINEAR),quality=60))
        if j==DEF[n]:i.resize((480,300),Image.LANCZOS).save(D+f'art/thumbs/{n}.webp',quality=82,method=6)
    X_=dict(f=F,m=M)
    if n=='leafwater':X_['s']=[LS[v] for v in W]
    if n=='topo':
        from scipy.ndimage import uniform_filter as UF
        a,b=[UF(np.asarray(Image.open(f'fin/hills_{q}.png').convert('L').resize((640,400))).astype('f4'),15) for q in(0,1)];e=UF((np.abs(b-np.median(b))<9).astype('f4'),25)>.97;pk=[]
        for sg in(1,-1):
            c_=np.where(e,sg*a,-1e9);c_[:70]=c_[330:]=-1e9;c_[:,:110]=c_[:,530:]=-1e9
            if pk:yy,xx=np.mgrid[:400,:640];c_[np.hypot(xx-pk[0][0],yy-pk[0][1])<130]=-1e9
            y,x=np.unravel_index(np.argmax(c_),c_.shape);pk.append([int(x),int(y),round(float(a[y,x])),round(float(b[y,x]))])
        X_['d']=pk;print(pk)
    if n=='ndvi':X_['s']=[uri(Image.open(f'fin/crop_{v}_n.png').convert('RGB').resize((560,350),Image.LANCZOS),quality=50) for v in W]
    if n=='thermal':X_['s']=[uri(Image.open('fin/ball_1.png').convert('RGB').resize((640,400),Image.LANCZOS),quality=86)]
    if n=='sig':
        from scipy.ndimage import gaussian_filter as GF
        a=np.asarray(Image.open('fin/trio_0.png').convert('RGB').resize((480,300),Image.LANCZOS)).astype('f4');w_=np.asarray(Image.open('fin/trio_0_m.png').convert('RGB').resize((480,300),Image.LANCZOS))[...,0]/255.;so=(GF(a[...,0]-a[...,1]*1.03,1.1)>0)*(1-(w_>.5));xx=np.linspace(0,1,480)[None];so=so*(xx>.22)*(xx<.82);so=GF(so.astype('f4'),.7);l=a@np.array([.3,.59,.11]);O_=np.zeros((300,480,3))
        for j,c_ in enumerate(((1-so)*(1-w_),so,w_)):O_[...,j]=np.clip((l/np.average(l,weights=c_))**(.62 if j==0 else .85)/2.4,0,1)*c_
        b=io.BytesIO();Image.fromarray((O_*255).astype('u1')//4*4).save(b,'WEBP',lossless=True,method=6);X_['s']=['data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()]
    if n=='basin':X_['d']=json.load(open('fin/basin.json'))
    if n=='insar':X_['d']=json.load(open('fin/volc_0.json'))
    if n=='lidar':X_['d']=json.load(open('fin/wood_0.json'))
    if n=='daynight':wm=np.asarray(Image.open('fin/tnight_0_m.png').convert('RGB').resize((800,500)))[...,0:1]/255.;sr=np.asarray(Image.open('fin/tsar_0.png').convert('RGB'))*(1-.80*wm);X_['s']=uri(Image.fromarray(sr.astype('u1')).convert('L').convert('RGB'),quality=72)
    if n in('soil','carbon','fire'):X_['d']=json.load(open('fin/'+dict(soil='pit_0',carbon='carb_1',fire='burn_0')[n]+'.json'))
    if n=='heat':X_['t']=uri(Image.open('fin/hot_t.png').convert('RGB').resize((320,200),Image.BOX),quality=86)
    if n=='models':X_['z']=[(lambda b:(Image.open(f'fin/zone_{i}.png').save(b,'WEBP',lossless=True),'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode())[1])(io.BytesIO()) for i in range(3)]
    if n=='flood':X_['d']=json.load(open('fin/flood_0.json'))
    if n=='relief2':
        import math
        C,K,FV=np.array((0,-66,70.)),np.array((0,4,-3.)),46;f_=K-C;f_/=np.linalg.norm(f_);rt=np.array([f_[1],-f_[0],0]);rt/=np.linalg.norm(rt);u_=np.cross(rt,f_)
        def pj(p):q=np.array(p,float)-C;k=320/math.tan(math.radians(FV/2))/(q@f_);return [round(float(320+(q@rt)*k),1),round(float(200-(q@u_)*k),1)]
        X_['d']=[]
        for v in W:
            z=json.load(open(f'fin/relief_{v}.json'));X_['d'].append(dict(pts=[pj(p) for p in z['pts']],peak=pj(z['peak']),prof=z['prof'],km=round(z['km'])))
    if n=='seasons':X_['e']=[uri(Image.open(f'fin/{q}.png').convert('RGB').resize((512,256),Image.LANCZOS),quality=78) for q in('earth','earth_m')]
    s='PH.'+n+'='+json.dumps(X_)+';';open(D+f'photos/{n}.js','w').write(s);print(n,len(s)//1024,'KB')
