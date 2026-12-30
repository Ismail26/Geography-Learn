import bpy,numpy as np,pickle,math,os,sys,time
D='/home/claude/hd/'
# ---------- noise ----------
rng=np.random.default_rng(7);P=rng.random((256,256)).astype('f4')
def vn(x,y):
    i=np.floor(x).astype(int);j=np.floor(y).astype(int);f=x-i;g=y-j;u=f*f*f*(f*(f*6-15)+10);v=g*g*g*(g*(g*6-15)+10)
    a=P[j&255,i&255];b=P[j&255,(i+1)&255];c=P[(j+1)&255,i&255];d=P[(j+1)&255,(i+1)&255]
    return (a+(b-a)*u)*(1-v)+(c+(d-c)*u)*v
def fbm(x,y,o=6,g=.5):
    s=0;a=.5
    for _ in range(o):
        s=s+a*vn(x,y);x,y=x*1.62-y*1.18+5.3,x*1.18+y*1.62+9.1;a*=g
    return s
def rid(x,y,o=7,g=.5):
    s=0;a=.5;w=1
    for _ in range(o):
        n=1-np.abs(2*vn(x,y)-1);n=n*n*w;s=s+a*n;w=np.clip(n*2,0,1);x,y=x*1.62-y*1.18+5.3,x*1.18+y*1.62+9.1;a*=g
    return s
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,t:a+(b-a)*t
def lin(c):c=np.array(c)/255.;return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def erode(h,cell,n=40,k=.35,tal=.7):
    """thermal-style smoothing of over-steep slopes, keeps ridges crisp"""
    p=n+2;h=np.pad(h,p,mode='edge')
    for _ in range(n):
        d=np.zeros_like(h)
        for ax,s in((0,1),(0,-1),(1,1),(1,-1)):
            q=h-np.roll(h,s,ax);m=np.clip(q-tal*cell,0,None)*k*.25;d-=m;d+=np.roll(m,-s,ax)
        h=h+d
    return h[p:-p,p:-p]
# ---------- scene ----------
def nt(o):o.use_nodes=True;return o.node_tree
class Scene:
    def __init__(s,el=28,az=-60,haze=(200,215,228),W=960,H=600,spp=40,clouds=.5,sunk=1.):
        bpy.ops.wm.read_factory_settings(use_empty=True);s.sc=sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=3;c.transparent_max_bounces=24;c.transmission_bounces=3;c.caustics_reflective=c.caustics_refractive=False
        sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.use_persistent_data=True
        sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';s.haze=haze;s.hz=(0,0)
        w=bpy.data.worlds.new('w');sc.world=w;t=nt(w);N=t.nodes;N.clear();L=t.links
        k=N.new('ShaderNodeTexSky');
        try:k.sky_type='MULTIPLE_SCATTERING'
        except Exception:k.sky_type='NISHITA'
        k.sun_elevation=math.radians(el);k.sun_rotation=math.radians(az);k.sun_disc=False;k.sun_intensity=1
        for a,v in(('aerosol_density',.6),('dust_density',.6),('air_density',1.)):
            if hasattr(k,a):setattr(k,a,v)
        bg=N.new('ShaderNodeBackground');bg.inputs[1].default_value=.13;out=N.new('ShaderNodeOutputWorld')
        g=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Incoming'],sp.inputs[0])
        neg=N.new('ShaderNodeVectorMath');neg.operation='SCALE';neg.inputs[3].default_value=-1;L.new(g.outputs['Incoming'],neg.inputs[0]);sp2=N.new('ShaderNodeSeparateXYZ');L.new(neg.outputs[0],sp2.inputs[0])
        def M(op,a,b=None,cl=False):
            m=N.new('ShaderNodeMath');m.operation=op;m.use_clamp=cl
            for i,q in enumerate((a,b)):
                if q is None:continue
                if isinstance(q,(int,float)):m.inputs[i].default_value=q
                else:L.new(q,m.inputs[i])
            return m.outputs[0]
        z=M('ADD',M('MAXIMUM',sp2.outputs[2],0.),.09);cm=N.new('ShaderNodeCombineXYZ');L.new(M('DIVIDE',sp2.outputs[0],z),cm.inputs[0]);L.new(M('DIVIDE',sp2.outputs[1],z),cm.inputs[1]);cm.inputs[2].default_value=3.3
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.62;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.57;n.inputs['Distortion'].default_value=.15;L.new(cm.outputs[0],n.inputs['Vector'])
        r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.55-.16*clouds;r.color_ramp.elements[1].position=.74-.12*clouds;L.new(n.outputs[0],r.inputs[0])
        fade=M('MULTIPLY',r.outputs[0],M('MULTIPLY',M('MULTIPLY',sp2.outputs[2],9.,True),.92 if clouds else 0.),True)
        mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(fade,mx.inputs[0]);L.new(k.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(7.2,7.35,7.7,1);hsv=N.new('ShaderNodeHueSaturation');hsv.inputs['Saturation'].default_value=.80;L.new(mx.outputs[2],hsv.inputs['Color']);L.new(hsv.outputs[0],bg.inputs[0]);cc=N.new('ShaderNodeCombineXYZ');L.new(sp2.outputs[0],cc.inputs[0]);L.new(sp2.outputs[1],cc.inputs[1]);L.new(M('MAXIMUM',sp2.outputs[2],.015),cc.inputs[2]);L.new(cc.outputs[0],k.inputs[0]);lp=N.new('ShaderNodeLightPath');b2=N.new('ShaderNodeBackground');b2.inputs[1].default_value=.098;h2=N.new('ShaderNodeHueSaturation');h2.inputs['Saturation'].default_value=1.75;L.new(k.outputs[0],h2.inputs['Color']);m2=N.new('ShaderNodeMix');m2.data_type='RGBA';L.new(fade,m2.inputs[0]);L.new(h2.outputs[0],m2.inputs[6]);m2.inputs[7].default_value=(11,11.1,11.3,1);L.new(m2.outputs[2],b2.inputs[0]);ms=N.new('ShaderNodeMixShader');L.new(lp.outputs['Is Camera Ray'],ms.inputs[0]);L.new(bg.outputs[0],ms.inputs[1]);L.new(b2.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],out.inputs[0])
        l=bpy.data.lights.new('s','SUN');l.energy=3.6*sunk;l.angle=.012;l.color=(1,.93,.82) if el<40 else (1,.96,.9);o=bpy.data.objects.new('s',l);sc.collection.objects.link(o)
        e,a=math.radians(el),math.radians(az);d=(math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e));import mathutils;o.rotation_euler=mathutils.Vector(d).to_track_quat('Z','Y').to_euler();s.tc=None;s.gs()
    def gs(s):pass
    def cam(s,pos,look,fov=42):
        import mathutils;c=bpy.data.cameras.new('c');c.angle=math.radians(fov);c.clip_end=5000;o=bpy.data.objects.new('c',c);o.location=pos;o.rotation_euler=(mathutils.Vector(look)-mathutils.Vector(pos)).to_track_quat('-Z','Y').to_euler();s.sc.collection.objects.link(o);s.sc.camera=o;s.cp=np.array(pos)
    def grid(s,x0,x1,y0,y1,nx,ny):
        s.g=(x0,x1,y0,y1,nx,ny);x=np.linspace(x0,x1,nx);y=np.linspace(y0,y1,ny);s.X,s.Y=np.meshgrid(x,y);s.cell=(x1-x0)/(nx-1);return s.X,s.Y
    def slope(s,h):
        gy,gx=np.gradient(h,(s.g[3]-s.g[2])/(s.g[5]-1),s.cell);return np.hypot(gx,gy),gx,gy
    def mesh(s,name,h,at,mat,keep=None):
        ny,nx=h.shape;v=np.stack([s.X,s.Y,h],-1).reshape(-1,3).astype('f4');i=np.arange(ny*nx).reshape(ny,nx);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        if keep is not None:
            q=q[keep.reshape(-1)[q].any(1)];u=np.unique(q);re=np.zeros(ny*nx,int);re[u]=np.arange(len(u));q=re[q];v=v[u];at={k:a.reshape(ny*nx,-1)[u] for k,a in at.items()}
        me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype('i4'));me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4'));me.update(calc_edges=True);me.shade_smooth()
        for k,a in at.items():
            a=np.asarray(a,'f4').reshape(len(v),-1)
            if a.shape[1]==3:
                t=me.attributes.new(k,'FLOAT_COLOR','POINT');t.data.foreach_set('color',np.concatenate([a,np.ones((len(v),1),'f4')],1).ravel())
            else:t=me.attributes.new(k,'FLOAT','POINT');t.data.foreach_set('value',a.ravel())
        o=bpy.data.objects.new(name,me);me.materials.append(mat);s.sc.collection.objects.link(o);return o
    def land(s,h,col,rough=None,emis=None,bump=1.,fine=6.,grass=None):
        m=bpy.data.materials.new('land');t=nt(m);N=t.nodes;L=t.links;b=N['Principled BSDF'];
        def A(n):q=N.new('ShaderNodeAttribute');q.attribute_name=n;return q
        co=N.new('ShaderNodeTexCoord');n1=N.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=fine;n1.inputs['Detail'].default_value=10;n1.inputs['Roughness'].default_value=.68;L.new(co.outputs['Object'],n1.inputs['Vector'])
        n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=fine*7;n2.inputs['Detail'].default_value=6;n2.inputs['Roughness'].default_value=.7;L.new(co.outputs['Object'],n2.inputs['Vector'])
        r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=.62;r.inputs[4].default_value=1.38;ad=N.new('ShaderNodeMath');ad.operation='ADD';L.new(n1.outputs[0],ad.inputs[0]);L.new(n2.outputs[0],ad.inputs[1]);hf=N.new('ShaderNodeMath');hf.operation='MULTIPLY';hf.inputs[1].default_value=.5;L.new(ad.outputs[0],hf.inputs[0]);L.new(hf.outputs[0],r.inputs[0])
        c=N.new('ShaderNodeVectorMath');c.operation='SCALE';L.new(A('col').outputs['Color'],c.inputs[0]);L.new(r.outputs[0],c.inputs[3]);L.new(c.outputs[0],b.inputs['Base Color'])
        rr=A('rough');L.new(rr.outputs['Fac'],b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.35
        bb=N.new('ShaderNodeBump');bb.inputs['Distance'].default_value=.05*bump*6/fine;ba=A('bmp');L.new(ba.outputs['Fac'],bb.inputs['Strength']);L.new(hf.outputs[0],bb.inputs['Height']);L.new(bb.outputs[0],b.inputs['Normal'])
        at=dict(col=col,rough=rough if rough is not None else np.full(h.shape,.92),bmp=np.ones(h.shape))
        if emis is not None:
            at['em']=emis;e=A('em');L.new(e.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1
        return s.mesh('land',h,at,m)
    def water(s,h,lv,deep=(10,46,58),shal=(60,128,124),k=1.4,wave=.5,ws=1.4,rough=.06,foam=None,col=None):
        d=np.clip((lv if np.isscalar(lv) else lv)-h,0,None);a=1-np.exp(-d*k*2.2);f=sm(0,1,a)[...,None];cl=lin(shal)*(1-f)+lin(deep)*f if col is None else col
        if foam is not None:cl=cl*(1-foam[...,None])+foam[...,None]*.9;a=np.maximum(a,foam)
        m=bpy.data.materials.new('w');t=nt(m);N=t.nodes;L=t.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['IOR'].default_value=1.333
        q=N.new('ShaderNodeAttribute');q.attribute_name='col';L.new(q.outputs['Color'],b.inputs['Base Color']);q=N.new('ShaderNodeAttribute');q.attribute_name='al';L.new(q.outputs['Fac'],b.inputs['Alpha'])
        co=N.new('ShaderNodeTexCoord');p=None
        for sc,am in((ws,1.),(ws*3.7,.35),(ws*13,.10)):
            n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=4;mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.6,1.5,1);L.new(co.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],n.inputs['Vector']);bb=N.new('ShaderNodeBump');bb.inputs['Strength'].default_value=wave;bb.inputs['Distance'].default_value=.16*am/ws;L.new(n.outputs[0],bb.inputs['Height'])
            if p:L.new(p.outputs[0],bb.inputs['Normal'])
            p=bb
        L.new(p.outputs[0],b.inputs['Normal']);z=np.broadcast_to(np.asarray(lv,'f8'),h.shape);return s.mesh('water',z.copy(),dict(col=cl,al=np.clip(a,0,1)*.97),m,keep=d>0)
    # ---------- trees ----------
    def kinds(s):
        if s.tc:return s.tc
        s.tc=[]
        for n in('oak','ash','pine','pine2','aspen'):
            q=pickle.load(open(D+n+'.pkl','rb'));vs=[];fs=[];uv=[];mi=[];off=0;ms=[]
            for k,g in enumerate(q):
                v=g['p'].reshape(-1,3);v=np.stack([v[:,0],-v[:,2],v[:,1]],1);f=g['i'].reshape(-1,3).astype(int);vs.append(v);fs.append(f+off);uv.append(g['uv'].reshape(-1,2)[f].reshape(-1,2));mi+= [k]*len(f);off+=len(v)
                m=bpy.data.materials.new(n+str(k));t=nt(m);N=t.nodes;L=t.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.62;b.inputs['Specular IOR Level'].default_value=.25;im=N.new('ShaderNodeTexImage');im.image=bpy.data.images.load(g['img'],check_existing=True)
                if g['leaf']:
                    # hue variation per instance, light through leaves
                    oi=N.new('ShaderNodeObjectInfo');hs=N.new('ShaderNodeHueSaturation');mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=.478;mr.inputs[4].default_value=.522;L.new(oi.outputs['Random'],mr.inputs[0]);L.new(mr.outputs[0],hs.inputs['Hue']);mv=N.new('ShaderNodeMapRange');mv.inputs[3].default_value=.55;mv.inputs[4].default_value=1.05;L.new(oi.outputs['Random'],mv.inputs[0]);L.new(mv.outputs[0],hs.inputs['Value']);hs.inputs['Saturation'].default_value=.82;L.new(im.outputs[0],hs.inputs['Color'])
                    tl=N.new('ShaderNodeBsdfTranslucent');L.new(hs.outputs[0],b.inputs['Base Color']);L.new(hs.outputs[0],tl.inputs[0]);a=N.new('ShaderNodeMixShader');a.inputs[0].default_value=.32;L.new(b.outputs[0],a.inputs[1]);L.new(tl.outputs[0],a.inputs[2]);tr=N.new('ShaderNodeBsdfTransparent');c=N.new('ShaderNodeMixShader');gt=N.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.4;L.new(im.outputs[1],gt.inputs[0]);L.new(gt.outputs[0],c.inputs[0]);L.new(tr.outputs[0],c.inputs[1]);L.new(a.outputs[0],c.inputs[2]);L.new(c.outputs[0],N['Material Output'].inputs[0])
                else:L.new(im.outputs[0],b.inputs['Base Color'])
                ms.append(m)
            v=np.concatenate(vs);h=v[:,2].max();v=v/h;f=np.concatenate(fs);me=bpy.data.meshes.new(n);me.from_pydata(v.tolist(),[],f.tolist());u=me.uv_layers.new();u.data.foreach_set('uv',np.concatenate(uv).astype('f4').ravel());[me.materials.append(m) for m in ms];me.polygons.foreach_set('material_index',np.array(mi,'i4'));me.shade_smooth();me.update();s.tc.append(me)
        return s.tc
    def scatter(s,meshes,pos,scale,idx=None,rot=None,seed=1,xy=1.):
        """many copies of meshes, one unit tall"""
        r=np.random.default_rng(seed);n=len(pos)
        if not n:return
        idx=r.integers(0,len(meshes),n) if idx is None else idx;rot=r.random(n)*6.283 if rot is None else rot
        for k,me in enumerate(meshes):
            w=np.where(idx==k)[0]
            if not len(w):continue
            pm=bpy.data.meshes.new('p');pm.from_pydata(np.asarray(pos)[w].tolist(),[],[])
            for nme,ty,a in(('sc','FLOAT',np.broadcast_to(scale,(n,))[w]),('rt','FLOAT',rot[w])):pm.attributes.new(nme,ty,'POINT').data.foreach_set('value',np.asarray(a,'f4').copy())
            o=bpy.data.objects.new('p',pm);s.sc.collection.objects.link(o);src=bpy.data.objects.new('src',me);g=bpy.data.node_groups.new('g','GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes;L=g.links;i=N.new('NodeGroupInput');u=N.new('NodeGroupOutput');q=N.new('GeometryNodeInstanceOnPoints');ob=N.new('GeometryNodeObjectInfo');ob.inputs[0].default_value=src;ob.inputs['As Instance'].default_value=True
            def At(nn):a=N.new('GeometryNodeInputNamedAttribute');a.data_type='FLOAT';a.inputs[0].default_value=nn;return [x for x in a.outputs if x.enabled and x.name=='Attribute'][0]
            cs=N.new('ShaderNodeCombineXYZ');a=At('sc');m=N.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=xy;L.new(a,m.inputs[0]);L.new(m.outputs[0],cs.inputs[0]);L.new(m.outputs[0],cs.inputs[1]);L.new(a,cs.inputs[2]);cr=N.new('ShaderNodeCombineXYZ');L.new(At('rt'),cr.inputs[2]);er=N.new('FunctionNodeEulerToRotation');L.new(cr.outputs[0],er.inputs[0]);L.new(i.outputs[0],q.inputs['Points']);L.new(ob.outputs['Geometry'],q.inputs['Instance']);L.new(cs.outputs[0],q.inputs['Scale']);L.new(er.outputs[0],q.inputs['Rotation']);L.new(q.outputs[0],u.inputs[0]);md=o.modifiers.new('g','NODES');md.node_group=g
    def forest(s,h,dens,n,size,kinds=(0,1,2,3),seed=3,near=None):
        """dens: 0..1 map on the grid; n: tries"""
        r=np.random.default_rng(seed);x0,x1,y0,y1,nx,ny=s.g;fx=r.random(n);fy=r.random(n);i=(fx*(nx-1)).astype(int);j=(fy*(ny-1)).astype(int);ok=r.random(n)<dens[j,i];i=i[ok];j=j[ok];px=mix(x0,x1,fx[ok]);py=mix(y0,y1,fy[ok]);sz=np.broadcast_to(size,h.shape)[j,i]*(.65+.6*r.random(len(i)));ms=[s.kinds()[k] for k in kinds];s.scatter(ms,np.stack([px,py,h[j,i]-sz*.03],1),sz,seed=seed+1);return len(i)
    def vol(s,pos,size,dens=1.4,col=(.32,.30,.29),scale=2.6,rise=0,seed=0.,emis=None,thr=.42):
        """a puff of smoke: box holding a noise volume shaped by a radial falloff"""
        bpy.ops.mesh.primitive_cube_add(size=2,location=pos);o=bpy.context.object;o.scale=size;m=bpy.data.materials.new('v');t=nt(m);N=t.nodes;L=t.links;N.remove(N['Principled BSDF']);v=N.new('ShaderNodeVolumePrincipled');v.inputs['Color'].default_value=(*col,1);v.inputs['Anisotropy'].default_value=.25;L.new(v.outputs[0],N['Material Output'].inputs['Volume']);return o,m,N,L,v
    def render(s,fn,mist=(20,120),hz=(196,212,226),hazemax=.75,ex=.55,sat=1.12):
        import OpenEXR;from PIL import Image,ImageEnhance
        sc=s.sc;vl=sc.view_layers[0];vl.use_pass_mist=True;vl.use_pass_object_index=True;w=sc.world.mist_settings;w.start,w.depth=mist;w.falloff='LINEAR';sc.view_settings.exposure=ex
        for o in bpy.data.objects:
            if o.name.startswith('water'):o.pass_index=1
        im=sc.render.image_settings
        try:im.media_type='MULTI_LAYER_IMAGE'
        except Exception:pass
        im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';sc.render.filepath=fn+'.exr';t=time.time();bpy.ops.render.render(write_still=True)
        try:im.media_type='IMAGE'
        except Exception:pass
        im.file_format='PNG';im.color_mode='RGB';im.color_depth='8';bpy.data.images['Render Result'].save_render(fn+'_c.png',scene=sc)
        with OpenEXR.File(fn+'.exr',separate_channels=True) as f:
            ch={n:c for p in f.parts for n,c in p.channels.items()};g=lambda k:next(np.array(c.pixels) for n,c in ch.items() if k in n)
            try:mi=g('Mist')
            except StopIteration:raise RuntimeError(str(list(ch)))
            ix=g('Index')
        a=np.asarray(Image.open(fn+'_c.png').convert('RGB')).astype('f4')/255;H,W=mi.shape;sky=mi>=.9999
        from scipy.ndimage import median_filter;mi=np.where(sky,mi,np.minimum(mi,median_filter(np.where(sky,0,mi),7)*1.02+.004))
        land=mi[~sky];cap=np.percentile(land,99) if land.size else 1;m=np.where(sky,0,np.minimum(mi,cap)**1.3*hazemax)[...,None];a=a*(1-m)+np.array(hz)/255*m
        # soft band where land meets sky
        q=Image.fromarray((np.clip(a,0,1)*255).astype('u1'));q=ImageEnhance.Color(q).enhance(sat);q=ImageEnhance.Contrast(q).enhance(1.05);q.save(fn+'.png');Image.fromarray(np.stack([(ix>.5)*255,sky*255,np.zeros_like(ix)],-1).astype('u1')).save(fn+'_m.png');os.remove(fn+'.exr');os.remove(fn+'_c.png');print(os.path.basename(fn),round(time.time()-t,1),'s',flush=True)
