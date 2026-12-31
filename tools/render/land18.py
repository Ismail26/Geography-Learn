"""Last six: a globe peeled into gores and stretched flat, one valley under six Sun heights, a mountain stained by three minerals. python land18.py W H SPP OUT scene:value ..."""
import sys
A18=sys.argv[1:];sys.argv=['x']
from land15 import *
ARG=A18
def gtex():
    f='/home/claude/hd/globe_circles.png'
    if os.path.exists(f):return f
    from PIL import Image
    a=np.asarray(Image.open('/home/claude/gx/art/world.webp').convert('RGB')).astype('f4');H,W=a.shape[:2];lo=np.radians((np.arange(W)+.5)/W*360-180)[None];la=np.radians(90-(np.arange(H)+.5)/H*180)[:,None];m=np.zeros((H,W),'f4')
    for p in(-60,-30,0,30,60):
        for q in range(-165,180,30):
            c=np.sin(la)*math.sin(math.radians(p))+np.cos(la)*math.cos(math.radians(p))*np.cos(lo-math.radians(q));d=np.degrees(np.arccos(np.clip(c,-1,1)));m=np.maximum(m,np.clip((7.6-d)/.25,0,1)*np.clip((d-6.2)/.25,0,1))
    a=np.clip(a*1.12+6,0,255);a=a*(1-m[...,None])+np.array((255,56,84))*m[...,None];Image.fromarray(a.astype('u1')).save(f);return f
def peel(v,**k):
    s=Scene(el=30,az=-120,clouds=0,sunk=.001,**k);studio(s,(60,52,46),None,760,(0,0,0));s.sc.world.node_tree.nodes['Background'].inputs[1].default_value=.35
    K=max(1e-3,1-float(sm(0,.56,v)));S=float(sm(.62,1,v));R=mix(.93,1.42,K);nl,nw=121,17;V=[];F=[];UV=[]
    for g in range(12):
        lc=math.radians(-165+30*g);al=K*lc;C=np.array((R/K*math.sin(al),-R+R/K*(1-math.cos(al))));n=np.array((math.sin(al),-math.cos(al)));t=np.array((math.cos(al),math.sin(al)));o=len(V)
        for i in range(nl):
            ph=math.radians(-90+180*i/(nl-1));st=mix(1,1/max(math.cos(ph),.02),S);r=R*math.cos(ph)
            for j in range(nw):
                d=math.radians(-15+30*j/(nw-1))*(.997 if .02<v<.97 else 1);p=C+n*(R*(math.cos(K*ph)-1)/K+r*(math.cos(K*d)-1)/K)+t*(r*math.sin(K*d)/K*st);V.append((p[0],p[1]+(1-K)*(R+.62),R*math.sin(K*ph)/K+.05));UV.append(((math.degrees(lc)+math.degrees(d)+180)/360,i/(nl-1)))
        F+=[(o+i*nw+j,o+i*nw+j+1,o+(i+1)*nw+j+1,o+(i+1)*nw+j) for i in range(nl-1) for j in range(nw-1)]
    me=bpy.data.meshes.new('gl');me.from_pydata([tuple(map(float,q)) for q in V],[],F);me.shade_smooth();u=me.uv_layers.new();u.data.foreach_set('uv',np.array([UV[q] for f in F for q in f],'f4').ravel());m=bpy.data.materials.new('gl');t=nt(m);N,L=t.nodes,t.links;p=N['Principled BSDF'];im=N.new('ShaderNodeTexImage');im.image=bpy.data.images.load(gtex());L.new(im.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.42;p.inputs['Coat Weight'].default_value=.12;ge=N.new('ShaderNodeNewGeometry');mx=N.new('ShaderNodeMixShader');b2=N.new('ShaderNodeBsdfDiffuse');b2.inputs[0].default_value=(*lin((226,218,200)),1);L.new(ge.outputs['Backfacing'],mx.inputs[0]);L.new(p.outputs[0],mx.inputs[1]);L.new(b2.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0]);me.materials.append(m);o=bpy.data.objects.new('gl',me);s.sc.collection.objects.link(o)
    wd=org('wt',(96,64,40),(140,98,62),1.2,.6,.12);nd=wd.node_tree;mp=nd.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.3,4,4);tn=[q for q in nd.nodes if q.type=='TEX_NOISE'][0];co=[q for q in nd.nodes if q.type=='TEX_COORD'][0];nd.links.new(co.outputs['Object'],mp.inputs[0]);nd.links.new(mp.outputs[0],tn.inputs[0]);bpy.ops.mesh.primitive_cube_add(size=1,location=(0,1.85,0));o=bpy.context.object;o.scale=(16,.3,10);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(wd)
    s.cam((0,-13.4,1.2),(0,0,.12),27.5);s.RK=dict(mist=(900,1000),hazemax=0,ex=.85,sat=1.08);return s
EL=(50,28,14,7,3,.8)
def skies(v,**k):
    i=round(v*5);el=EL[i];s=Scene(el=el,az=-9,clouds=.5,sunk=(1.7,1.6,1.3,1.,.62,.3)[i],**k)
    l=[o for o in bpy.data.objects if o.type=='LIGHT'][0].data;l.color=((1,.96,.9),(1,.93,.82),(1,.84,.64),(1,.70,.42),(1,.52,.24),(1,.38,.15))[i]
    T_=((1,1,1),(1,1,.99),(.96,.88,.76),(.86,.64,.46),(.56,.31,.22),(.27,.14,.13))[i]
    for q in s.sc.world.node_tree.nodes:
        if q.type=='MIX' and q.data_type=='RGBA':c_=q.inputs[7].default_value;q.inputs[7].default_value=(c_[0]*T_[0],c_[1]*T_[1],c_[2]*T_[2],1)
    X,Y=s.grid(-120,120,-30,330,1300,1800);q=(fbm(X*.035,Y*.035,6)-.5)*2;c=np.abs(X-3-10*np.sin(Y*.04+.4));w=7+q*3+.10*np.clip(Y,0,99);h=mix(-2.2,.9,sm(w-2,w+3.,c))+q*1.6*sm(12,40,c)+fbm(X*.8,Y*.8,5)*.14+sm(110,250,Y+np.abs(X)*.3)*(5+rid(X*.011+2,Y*.011,8)*46);sl,_,_=s.slope(h);col=green(X,Y,(82,112,48),(118,132,66));col=bl(col,rock(X,Y,h),sm(1.,1.6,sl));col=bl(col,lin((186,168,126)),sm(.4,-.1,h));s.land(h,col,fine=3,bump=1.1);s.water(h,-.05,deep=(8,40,58),shal=(50,104,108),k=1.,wave=.16,ws=.9,rough=.03);s.forest(h,(h>.6)*(h<26)*sm(1.4,.9,sl)*sm(.40,.48,fbm(X*.035+3,Y*.035,5))*(Y>-6),70000,4.6,kinds=(0,1,2,3),seed=4);G=lookup(h,s.g);s.scatter([s.kinds()[0]],[(-15.5,-5,float(G(-15.5,-5))-.1),(17.5,1,float(G(17.5,1))-.1)],np.array([9.5,8.2]),seed=2)
    s.cam((0,-28,4.6),(0,30,14.8),56);s.RK=dict(mist=(70,430),hz=((186,206,226),(188,206,222),(214,208,196),(228,190,156),(222,154,116),(150,104,104))[i],hazemax=(.5,.5,.52,.55,.6,.6)[i],ex=(.36,.40,.52,.72,1.0,1.45)[i],sat=(1.12,1.1,1.1,1.1,1.1,1.1)[i]);return s
def rocks(v,**k):
    s=Scene(el=36,az=-118,clouds=.3,sunk=1.9,**k);X,Y=s.grid(-80,80,-34,190,1500,1800);q=(fbm(X*.045,Y*.045,6)-.5)*2;R=np.hypot(X*.82,(Y-22)*1.05)+q*5;gu=rid(X*.10+2,Y*.10,7);H=25*np.exp(-(R/19)**2.0);st=H*.42;ter=(np.floor(st)+sm(.25,.75,st-np.floor(st)))/.42;h=mix(H,ter,.55)+(gu-.4)*4.2*sm(.6,6,H)+q*1.1+fbm(X*.7,Y*.7,5)*.22+sm(90,150,Y)*(4+rid(X*.014+1,Y*.014,7)*26);sl,_,_=s.slope(h);n1,n2=(fbm(X*.13+3,Y*.13,6)-.5)*2,(fbm(X*.11+9,Y*.11+4,6)-.5)*2
    base=lin((176,146,112))*(.66+.55*fbm(X*.6,Y*.6,6)+.10*np.sin(h*2.6))[...,None]
    ir=sm(13.5,16.5,h+n1*4)*(R<30);cy=sm(1.15,.85,np.hypot((X+11)/8.5,(h-7.5)/5.2)+n2*.42)*(Y<24);lm=sm(1.12,.86,np.hypot((X-13)/9.5,(h-7)/4.6)+n1*.34)*(Y<24);cy=cy*(1-ir);lm=lm*(1-ir)*(1-cy);tx=(.70+.5*fbm(X*.9,Y*.9,6))[...,None];col=bl(base,lin((142,58,34))*tx,ir*.92);col=bl(col,lin((226,214,188))*tx,cy*.85);col=bl(col,lin((150,144,130))*tx*(1+.10*np.sin(h*7))[...,None],lm*.9);bush=sm(.60,.66,fbm(X*.4,Y*.4,5))*(H<3)*.6;col=bl(col,lin((104,110,66)),bush);s.land(h,col,fine=3,bump=1.5);s.zn=np.stack([cy,ir,lm],-1);r=np.random.default_rng(3);G=lookup(h,s.g);n=1500;x,y=r.uniform(-50,50,n),r.uniform(-28,60,n);H0=lookup(H,s.g)(x,y);ok=H0<2.5;T=[tuft(f'rk{j}',a,12,1.,.05,.6,j) for j,a in enumerate((((110,118,66),(140,140,84)),((94,104,60),(150,140,90))))];s.scatter(T,np.stack([x,y,G(x,y)],1)[ok],r.uniform(.4,1.,ok.sum()),seed=2);s.cam((0,-46,11.5),(0,20,9.2),47);s.RK=dict(mist=(70,300),hazemax=.4,ex=.12);return s
def zpass(s,fn):
    sc=s.sc;w=bpy.data.worlds.new('d');sc.world=w;nt(w).nodes['Background'].inputs[1].default_value=0;[setattr(o,'hide_render',True) for o in bpy.data.objects if o.type=='LIGHT']
    for m in bpy.data.materials:
        if not m.node_tree:continue
        N,L=m.node_tree.nodes,m.node_tree.links;out=[q for q in N if q.type=='OUTPUT_MATERIAL'];e=N.new('ShaderNodeEmission')
        if not out:continue
        if m.name[:4]=='land':a=N.new('ShaderNodeAttribute');a.attribute_name='col';L.new(a.outputs['Color'],e.inputs[0])
        else:e.inputs[0].default_value=(0,0,0,1)
        L.new(e.outputs[0],out[0].inputs[0])
    me=[m for m in bpy.data.meshes if m.name[:4]=='land'][0];z=s.zn.reshape(-1,3);me.attributes['col'].data.foreach_set('color',np.concatenate([z,np.ones((len(z),1))],1).astype('f4').ravel());sc.cycles.samples=8;sc.view_settings.view_transform='Raw' if 0 else 'Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;im=sc.render.image_settings
    try:im.media_type='IMAGE'
    except Exception:pass
    im.file_format='PNG';im.color_mode='RGB';sc.render.filepath=fn+'_z.png';bpy.ops.render.render(write_still=True)
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(fn,**getattr(q,'RK',{}))
            if n_=='rocks':zpass(q,fn)
            print('ok',a,flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
