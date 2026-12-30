from scenes import *
def cumulus(cx,cy,base,w,h,seed,n=260,flat=.10):
    """points and radii for one heaped cloud: a flat base, billows that get smaller upward and outward"""
    r=np.random.default_rng(seed);P=[];R=[];T=[(cx+r.normal(0,.30)*w,cy+r.normal(0,.22)*w,r.uniform(.45,1.)) for _ in range(max(3,int(w/5)+3))]
    for i in range(n):
        tx,ty,th=T[i%len(T)];u=r.random()**1.15;top=h*th*(1-.35*abs(tx-cx)/w);z=u*top;sp=w*.24*(1-.72*u);x=tx+r.normal(0,1)*sp;y=ty+r.normal(0,1)*sp*.8;rad=(w*.105*(1-.42*u)+.35)*r.uniform(.6,1.25);P.append((x,y,base+rad*.55+z));R.append(rad)
    return np.array(P),np.array(R)
def clouds_(s,P,R,base=None,dens=5.,vox=.36,col=(.985,.987,.99),amp=1.05,bil=.26,name='cl',pad=3.,soft=1.15,stretch=None):
    """points -> distance field carved by cellular billows and fine noise -> fog grid. bil: size of billows (bigger = finer)"""
    me=bpy.data.meshes.new(name);me.from_pydata(P.tolist(),[],[]);me.attributes.new('rad','FLOAT','POINT').data.foreach_set('value',np.asarray(R,'f4').copy());o=bpy.data.objects.new(name,me);s.sc.collection.objects.link(o)
    m=bpy.data.materials.new(name);t=nt(m);N=t.nodes;L=t.links;N.remove(N['Principled BSDF']);v=N.new('ShaderNodeVolumePrincipled');v.inputs['Color'].default_value=(*col,1);v.inputs['Anisotropy'].default_value=.45;v.inputs['Density'].default_value=dens;L.new(v.outputs[0],N['Material Output'].inputs['Volume'])
    G=bpy.data.node_groups.new(name,'GeometryNodeTree');G.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');G.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry');gn=G.nodes;gl=G.links;i=gn.new('NodeGroupInput');u=gn.new('NodeGroupOutput')
    def M(op,x,y=None,c=False):
        q=gn.new('ShaderNodeMath');q.operation=op;q.use_clamp=c
        for k,z in enumerate((x,y)):
            if z is None:continue
            if isinstance(z,(int,float)):q.inputs[k].default_value=z
            else:gl.new(z,q.inputs[k])
        return q.outputs[0]
    on=lambda n,nm:[x for x in n.outputs if x.enabled and x.name==nm][0]
    pos=gn.new('GeometryNodeInputPosition').outputs[0];mp=gn.new('GeometryNodeMeshToPoints');gl.new(i.outputs[0],mp.inputs[0]);pts=mp.outputs[0]
    sn=gn.new('GeometryNodeSampleNearest');gl.new(pts,sn.inputs[0]);sn.domain='POINT'
    def samp(field,ty):
        q=gn.new('GeometryNodeSampleIndex');q.data_type=ty;q.domain='POINT';gl.new(pts,q.inputs[0]);gl.new(field,[x for x in q.inputs if x.enabled and x.name=='Value'][0]);gl.new(sn.outputs[0],q.inputs['Index']);return on(q,'Value')
    at=gn.new('GeometryNodeInputNamedAttribute');at.data_type='FLOAT';at.inputs[0].default_value='rad';rad=samp(on(at,'Attribute'),'FLOAT');pp=samp(gn.new('GeometryNodeInputPosition').outputs[0],'FLOAT_VECTOR');vd=gn.new('ShaderNodeVectorMath');vd.operation='DISTANCE';gl.new(pos,vd.inputs[0]);gl.new(pp,vd.inputs[1]);dist=vd.outputs['Value']
    # warp, then two sizes of billow and a fine fray
    nz=gn.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=bil*.9;nz.inputs['Detail'].default_value=3;gl.new(pos,nz.inputs['Vector']);wv=gn.new('ShaderNodeVectorMath');wv.operation='SCALE';wv.inputs[3].default_value=.9/bil;gl.new(nz.outputs['Color'],wv.inputs[0]);wa=gn.new('ShaderNodeVectorMath');wa.operation='ADD';gl.new(pos,wa.inputs[0]);gl.new(wv.outputs[0],wa.inputs[1]);wpos=wa.outputs[0]
    if stretch:
        mu=gn.new('ShaderNodeVectorMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=stretch;gl.new(wpos,mu.inputs[0]);wpos=mu.outputs[0]
    tot=None
    for sc,am in((bil*.62,1.15),(bil*1.5,.62),(bil*3.4,.40),(bil*7.5,.20)):
        q=gn.new('ShaderNodeTexVoronoi');q.feature='F1';q.inputs['Scale'].default_value=sc;gl.new(wpos,q.inputs['Vector']);z=M('MULTIPLY',M('SUBTRACT',q.outputs['Distance'],.5),am*.52/bil*amp);tot=z if tot is None else M('ADD',tot,z)
    fr=gn.new('ShaderNodeTexNoise');fr.inputs['Scale'].default_value=bil*13;fr.inputs['Detail'].default_value=5;fr.inputs['Roughness'].default_value=.62;gl.new(pos,fr.inputs['Vector']);tot=M('ADD',tot,M('MULTIPLY',M('SUBTRACT',fr.outputs[0],.5),.30/bil*amp))
    sd=M('ADD',M('SUBTRACT',dist,M('MULTIPLY',rad,1.18)),tot);d=M('MULTIPLY',M('MULTIPLY',sd,-1.),soft,True)
    if base is not None:
        sp=gn.new('ShaderNodeSeparateXYZ');gl.new(pos,sp.inputs[0]);d=M('MULTIPLY',d,M('MULTIPLY',M('SUBTRACT',M('ADD',sp.outputs[2],M('MULTIPLY',fr.outputs[0],1.3)),base+.55),1.3,True))
    lo=P.min(0)-R.max()*1.3-pad;hi=P.max(0)+R.max()*1.3+pad
    if base is not None:lo[2]=base-1.2
    vc=gn.new('GeometryNodeVolumeCube');vc.inputs['Min'].default_value=lo.tolist();vc.inputs['Max'].default_value=hi.tolist()
    for ax,nn in enumerate(('Resolution X','Resolution Y','Resolution Z')):vc.inputs[nn].default_value=int(min(420,(hi[ax]-lo[ax])/vox))
    gl.new(d,vc.inputs['Density']);st=gn.new('GeometryNodeSetMaterial');st.inputs['Material'].default_value=m;gl.new(vc.outputs[0],st.inputs[0]);gl.new(st.outputs[0],u.inputs[0]);md=o.modifiers.new('g','NODES');md.node_group=G;c=s.sc.cycles;c.volume_bounces=8;c.max_bounces=10;c.volume_step_rate=1.4;c.volume_max_steps=512;return o
def flatland(s,seed=0,cam=(0,-30,5.5)):
    X,Y=s.grid(-110,110,-26,230,1200,1300);h=fbm(X*.03+seed,Y*.03,6)*3.4-1.2+fbm(X*.8,Y*.8,4)*.10+rid(X*.012+seed,Y*.012,7)*13*sm(130,220,Y);h=h*sm(-26,0,Y+8)+.0;sl,_,_=s.slope(h);u=(np.floor(X/13+np.floor(Y/11)*.41)*7+np.floor(Y/11)*3)%5;F=np.stack([lin(c) for c in((126,146,70),(194,176,104),(104,130,60),(150,134,84),(150,162,92))])[u.astype(int)%5]*(.7+.6*fbm(X*.7,Y*.7,5)[...,None]);col=bl(green(X,Y,(92,114,54),(128,136,72)),F,sm(.44,.48,fbm(X*.03+9,Y*.03,4)));s.land(h,col,fine=2.4,bump=1.);edge=(np.minimum(np.abs((X/13+np.floor(Y/11)*.41)%1-.5),.5)>.485)|(np.abs((Y/11)%1-.5)>.485);den=sm(.52,.62,fbm(X*.06+3,Y*.06+8,5))*.8+edge*.5;return X,Y,h,den
def clouds(v,**k):
    s=Scene(el=40,az=-112,clouds=0,sunk=1.9,**k);X,Y,h,den=flatland(s);s.forest(h,den*(Y>-14),130000,.85,kinds=(0,1),seed=4);b=125*(30-mix(6,27,v))/100*.93;q=mix(.42,1.,sm(0,.75,v));r=np.random.default_rng(3);PP=[];RR=[]
    for (x,y,w,hh) in((-3,72,26,15),(-44,86,22,11),(40,80,24,13),(-78,120,30,13),(12,128,34,14),(80,130,34,15),(-28,170,40,15),(48,185,44,15),(-100,190,40,14)):
        p,rd=cumulus(x,y,b,w*q,hh*q*mix(.55,1.15,v),int(abs(x)*7+y),n=int(60+70*q));PP.append(p);RR.append(rd)
    [clouds_(s,a,c,base=b,name=f'cl{i}',vox=.17 if i<3 else .34) for i,(a,c) in enumerate(zip(PP,RR))];s.cam((0,-30,5.),(0,72,15.5),50);return s
def rainvol(s,x0,x1,y0,y1,z0,z1,dens=.045,col=(.30,.36,.42)):
    bpy.ops.mesh.primitive_cube_add(size=2,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=((x1-x0)/2,(y1-y0)/2,(z1-z0)/2);m=bpy.data.materials.new('rain');o.data.materials.append(m);t=nt(m);N=t.nodes;L=t.links;N.remove(N['Principled BSDF']);v=N.new('ShaderNodeVolumePrincipled');v.inputs['Color'].default_value=(*col,1);v.inputs['Density Attribute'].default_value='';L.new(v.outputs[0],N['Material Output'].inputs['Volume']);g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.42,.3,.03);mp.inputs['Rotation'].default_value=(0,.06,0);L.new(g.outputs['Position'],mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.;n.inputs['Detail'].default_value=4;L.new(mp.outputs[0],n.inputs['Vector']);co=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');L.new(co.outputs['Object'],sp.inputs[0])
    def M(op,a,b,c=False):
        q=N.new('ShaderNodeMath');q.operation=op;q.use_clamp=c
        for k,z in enumerate((a,b)):
            if isinstance(z,(int,float)):q.inputs[k].default_value=z
            else:L.new(z,q.inputs[k])
        return q.outputs[0]
    e=M('MULTIPLY',M('SUBTRACT',1.,M('POWER',M('ABSOLUTE',sp.outputs[0],0.),2.5)),M('SUBTRACT',1.,M('POWER',M('ABSOLUTE',sp.outputs[1],0.),2.5)));L.new(M('MULTIPLY',M('MULTIPLY',M('MULTIPLY',M('SUBTRACT',n.outputs[0],.34),3.2,True),e,True),dens),v.inputs['Density'])
def front(v,**k):
    s=Scene(el=38,az=-108,clouds=0,sunk=1.9,**k);X,Y,h,den=flatland(s,seed=3);F=(mix(-120,700,v)-320)/6.86;r=np.random.default_rng(6);T=[];A=[]
    for i in range(900):
        x,y=r.normal(0,11),r.uniform(6,44);
        if abs(x)<26 and all((x-a)**2+(y-b)**2>5.2 for a,b,_ in T):
            ii=int((x+110)/220*1199);jj=int((y+26)/256*1299);T.append((x,y,h[jj,ii]))
    P=np.array(T);nr=np.hypot(P[:,0],(P[:,1]-26)*.8)<9;s.scatter(houses(),P[~nr],np.full((~nr).sum(),.95),seed=2);s.scatter(towers(),P[nr],np.full(nr.sum(),.85),seed=3);dd=cKDTree(P[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);s.forest(h,den*(dd>1.6),130000,.85,kinds=(0,1),seed=4)
    y0=72.;b=5.2;Q=[];R=[]
    def add(x,y,z,rr):Q.append((x,y,z));R.append(rr)
    for i in range(170):   # tower
        u=r.random()**.8;w=mix(9.5,5.6,u);add(F-3+u*3+r.normal(0,.5)*w,y0+r.normal(0,.55)*w,b+1.5+u*20,r.uniform(1.8,3.4)*mix(1.15,.8,u))
    for i in range(80):    # flanking heads behind
        u=r.random();add(F-15-u*13+r.normal(0,1.6),y0+r.normal(0,6),b+1+r.random()**1.4*mix(13,4.5,u),r.uniform(1.5,2.7))
    s1=clouds_(s,np.array(Q),np.array(R),base=b,name='cb',vox=.26);Q=[];R=[]
    for i in range(260):   # anvil, blown ahead by high winds
        u=r.random();a=r.uniform(-1,1);add(F-13+u*44,y0+a*mix(9,15,u),b+21.3+r.normal(0,.35)+u*1.2,mix(2.1,1.3,u)*r.uniform(.85,1.2))
    clouds_(s,np.array(Q),np.array(R),name='anvil',vox=.34,bil=.34,amp=.42,soft=.45,dens=1.2,stretch=(.35,1.,1.));Q=[];R=[]
    for i in range(90):    # low sheet trailing behind
        u=r.random();add(F-26-u*34,y0+r.normal(0,9),b+2.2+r.random()*2.6,r.uniform(1.4,2.4))
    clouds_(s,np.array(Q),np.array(R),base=b+.6,name='low',vox=.36);
    for i,(dx,y,w) in enumerate(((44,95,12),(66,120,16),(-84,100,13),(-100,130,16))):
        p,rd=cumulus(F+dx,y,8.5 if dx>0 else 12,w,5 if dx>0 else 3.6,40+i,n=40);clouds_(s,p,rd,base=8.5 if dx>0 else 12,name=f'fair{i}',vox=.42)
    rainvol(s,F-17,F+3,y0-9,y0+9,-1,b+2,dens=.30);s.cam((0,-30,5.),(0,72,15.5),50);return s
def rainshadow(v,**k):
    s=Scene(el=36,az=-118,clouds=0,sunk=1.8,**k);X,Y=s.grid(-105,105,-60,190,1300,1450);n=fbm(X*.05,Y*.05,6)-.5;x=X-3-3*np.sin(Y*.035)-n*7;pr=np.where(x<0,np.clip(1+x/43,0,1)**1.25,np.clip(1-x/36,0,1)**1.35);en=sm(-14,34,Y+n*10);r=rid(X*.05+2,Y*.05+1,9)*.75+rid(X*.12+5,Y*.12,7)*.25;h=pr*en*(9.5+r*21)+r*pr*(1-en)*3+fbm(X*.7,Y*.7,5)*.14+.35+n*1.4*sm(0,.2,1-pr);sea=sm(-44,-52,X+n*14+4*np.sin(Y*.06));h=mix(h,-2.6,sea);h=erode(h,s.cell,6,tal=1.5);sl,_,_=s.slope(h);z=h+n*3.5;dry=sm(-3.,11.,x+n*20+(fbm(X*.35,Y*.35,5)-.5)*9)
    wet=green(X,Y,(66,96,40),(98,120,54));des=green(X,Y,(204,164,108),(178,132,86),.10);col=bl(wet,des,dry);col=bl(col,rock(X,Y,h,.35,(122,112,102),(84,78,74)),np.maximum(sm(1.15,1.8,sl),sm(11.8,14.5,z)));col=bl(col,rock(X,Y,h,.5,(186,132,92),(136,88,62)),dry*sm(.35,.9,sl)*sm(16,11,z)*.85);col=bl(col,np.array([.86,.89,.92]),sm(12.8,16.5,z+(1-dry)*1.4+(fbm(X*.5,Y*.5,5)-.5)*3)*sm(2.2,1.0,sl));col=bl(col,lin((216,198,156)),sm(.55,.1,h)*sm(-36,-46,X));s.land(h,col,fine=2.6,bump=1.4);s.water(np.where(X<-28,h,60),0.,deep=(10,62,86),shal=(74,158,154),k=.7,wave=.5,ws=.7,foam=np.clip(sm(.3,.05,-h)*(h<0)*(.2+fbm(X,Y,5)),0,1))
    s.forest(h,sm(.62,.25,dry)*sm(1.5,.9,sl)*sm(12.8,10.5,z)*(h>.6)*(.35+.65*sm(.36,.5,fbm(X*.09+3,Y*.09+8,5))),330000,.68,kinds=(2,3,0,1),seed=4);s.forest(h,dry*(x>10)*(sl<.7)*.07,60000,.30,kinds=(1,),seed=7)
    q=np.random.default_rng(4);P=[];R=[]
    for i in range(420):
        yy=q.uniform(20,105);u=q.random()**.8;xx=mix(-33,-5,u)+3+3*math.sin(yy*.035);zt=h[int((yy+60)/250*1449),int(np.clip((xx+105)/210*1299,0,1299))];P.append((xx,yy,max(7.8,min(zt+1.2,12.5))+q.random()*mix(2.2,4.6,u)));R.append(q.uniform(1.5,2.9))
    clouds_(s,np.array(P),np.array(R),base=6.9,name='oro',vox=.30);rainvol(s,-34,-3,2,70,0,9.5,dens=.10);s.cam((0,-74,20),(0,30,8.6),50)
    prof=[float(h[int((5+60)/250*1449):int((45+60)/250*1449),int((a+105)/210*1299)].max()) for a in np.linspace(-46,46,24)];open('prof.txt','w').write(str([round(a,1) for a in prof]));return s
def layers(v,**k):
    if v<.5:
        s=clouds(.52,**k);s.sc.collection.objects.unlink(s.sc.camera);s.cam((0,-30,5.),(0,72,20),62);return s
    s=Scene(el=40,az=-112,clouds=0,sunk=1.9,**k);X,Y=s.grid(-900,900,-60,1500,1500,1500);h=fbm(X*.012,Y*.012,6)*7+rid(X*.004,Y*.004,7)*18*sm(300,900,Y);u=(np.floor(X/13+np.floor(Y/11)*.41)*7+np.floor(Y/11)*3)%5;F=np.stack([lin(c) for c in((126,146,70),(194,176,104),(104,130,60),(150,134,84),(150,162,92))])[u.astype(int)%5]*(.7+.6*fbm(X*.3,Y*.3,5)[...,None]);col=bl(green(X,Y,(70,92,42),(112,122,64),.02),F,sm(.44,.5,fbm(X*.012+9,Y*.012,5)));rv=np.abs(X-60*np.sin(Y*.012)-30*np.sin(Y*.031)-20);col=bl(col,lin((52,92,112)),sm(3.6,2.4,rv));s.land(h,col,fine=.6,bump=1.);r=np.random.default_rng(3)
    for i in range(26):
        y=70+930*r.random()**1.25;x=r.uniform(-.62,.62)*(y+60);w=r.uniform(16,40)*(1+y/900);p,rd=cumulus(x,y,14,w,r.uniform(7,17),i,n=70);clouds_(s,p,rd,base=14,name=f'cl{i}',vox=max(.75,.0050*y),bil=.20 if y<300 else .11)
    s.cam((0,-30,50),(0,72,34),62);return s
RK_=dict(rainshadow=dict(mist=(90,260),hazemax=.16,ex=.36),layers=dict(mist=(60,1000),hazemax=.93,hz=(196,216,234)))
if __name__=='__main__':
    W,H,sp=map(int,sys.argv[1:4]);O=sys.argv[4]+'/';os.makedirs(O,exist_ok=True)
    for a in sys.argv[5:]:
        n,v=a.split(':');fn=O+f'{n}_{v}'
        if os.path.exists(fn+'_m.png'):continue
        try:s=globals()[n](float(v),W=W,H=H,spp=sp);s.render(fn,**dict(dict(mist=(90,330),hz=(198,214,228),hazemax=.55,ex=.42),**RK_.get(n,{})))
        except Exception as e:
            import traceback;print('FAIL',a,traceback.format_exc()[-500:],flush=True)
