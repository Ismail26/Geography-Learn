"""Detailed buildings: recessed windows, curtain walls, setbacks, balconies, roof plant; tiled houses. Same call as the old bld()."""
import bpy,math,zlib,numpy as np
LIT=[0.]   # share of windows lit at night
def _lin(c):c=np.array(c[:3],float)/255;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def _mat(key,c,ro=.8,met=0.,kind='wall',lit=0.):
    k=f'B_{key}_{kind}_{"_".join(str(int(q)) for q in np.asarray(c))}_{lit}'
    if k in bpy.data.materials:return bpy.data.materials[k]
    m=bpy.data.materials.new(k);m.use_nodes=True;t=m.node_tree;N,L=t.nodes,t.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=met;col=(*_lin(c),1)
    co=N.new('ShaderNodeTexCoord');oi=N.new('ShaderNodeObjectInfo')
    def M(op,a,d=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,z in enumerate((a,d)):
            if z is None:continue
            if isinstance(z,(int,float)):q.inputs[i].default_value=z
            else:L.new(z,q.inputs[i])
        return q.outputs[0]
    def R(x,a,d,e,f):q=N.new('ShaderNodeMapRange');[setattr(q.inputs[i+1],'default_value',z) for i,z in enumerate((a,d,e,f))];L.new(x,q.inputs[0]);return q.outputs[0]
    def noise(sc,det=5,mp=None):
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;src=co.outputs['Object']
        if mp:q=N.new('ShaderNodeMapping');q.inputs['Scale'].default_value=mp;L.new(src,q.inputs[0]);src=q.outputs[0]
        L.new(src,n.inputs['Vector']);return n.outputs[0]
    def scaled(f):v=N.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=col[:3];L.new(f,v.inputs[3]);L.new(v.outputs[0],b.inputs['Base Color'])
    at=N.new('ShaderNodeAttribute');at.attribute_name='rv'
    if kind in('wall','roof'):
        f=M('MULTIPLY',M('MULTIPLY',R(noise(5.),.3,.7,.84,1.12),R(noise(7.,4,(1,1,.10)),.35,.75,1.07,.80)),R(oi.outputs['Random'],0,1,.84,1.14))
        if kind=='roof':
            w=N.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=7.;w.inputs['Distortion'].default_value=.4;L.new(co.outputs['Object'],w.inputs['Vector']);f=M('MULTIPLY',f,R(w.outputs['Fac'] if 'Fac' in w.outputs else w.outputs[1],0,1,.66,1.1));bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.02;L.new(w.outputs[1],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
        scaled(f)
    elif kind=='pane':    # ordinary window: dark room, some curtains
        rv=at.outputs['Fac'];mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(R(rv,.62,.70,0,.75),mx.inputs[0]);mx.inputs[6].default_value=col;mx.inputs[7].default_value=(.42,.39,.33,1);L.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['IOR'].default_value=1.9
    elif kind=='curtain': # mirror-like glass wall, each pane a little different
        rv=at.outputs['Fac'];scaled(M('MULTIPLY',R(rv,0,1,.62,1.25),R(oi.outputs['Random'],0,1,.82,1.15)));bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.006;L.new(noise(3.2,2),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    else:b.inputs['Base Color'].default_value=col
    if kind in('pane','curtain') and lit>0:
        on=M('LESS_THAN',M('FRACT',M('ADD',M('MULTIPLY',at.outputs['Fac'],7.31),M('MULTIPLY',oi.outputs['Random'],3.7))),lit);b.inputs['Emission Color'].default_value=(1,.56,.22,1);L.new(M('MULTIPLY',on,R(at.outputs['Fac'],0,1,.16,.95)),b.inputs['Emission Strength'])
    return m
GL=((118,150,172),(96,138,146),(150,164,176),(128,120,104),(86,118,152))
def bld(name,w,d,h,wall,roof=None,fl=.32,rh=.5):
    V=[];F=[];M=[];RV=[];r=np.random.default_rng(zlib.crc32(name.encode()));x,y=w/2,d/2
    def q(a,m,rv=None):i=len(V);V.extend(a);F.append(tuple(range(i,i+len(a))));M.append(m);RV.append(r.random() if rv is None else rv)
    def box(x0,x1,y0,y1,z0,z1,m,bot=False):
        P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for i in range(4):a,b=P[i],P[(i+1)%4];q([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],m)
        q([(*p,z1) for p in P],m)
        if bot:q([(*p,z0) for p in P[::-1]],m)
    # a face: origin, direction along it, outward normal
    def faces(X,Y):return (((-X,-Y),(1,0),(0,-1),2*X),((X,-Y),(0,1),(1,0),2*Y),((X,Y),(-1,0),(0,1),2*X),((-X,Y),(0,-1),(-1,0),2*Y))
    def P(f,a,z,o=0.):(ox,oy),(dx,dy),(nx,ny),_=f;return(ox+dx*a+nx*o,oy+dy*a+ny*o,z)
    def rect(f,a,b,z0,z1,o,m,rv=None):q([P(f,a,z0,o),P(f,b,z0,o),P(f,b,z1,o),P(f,a,z1,o)],m,rv)
    def hole(f,a0,a1,z0,z1,a,b,u,v,dp,mg,mf=None):
        """wall cell with a recessed window"""
        rect(f,a0,a1,z0,u,0,0);rect(f,a0,a1,v,z1,0,0);rect(f,a0,a,u,v,0,0);rect(f,b,a1,u,v,0,0);mf=0 if mf is None else mf
        for s0,s1 in(((a,u),(b,u)),((b,u),(b,v)),((b,v),(a,v)),((a,v),(a,u))):q([P(f,*s0,0),P(f,*s1,0),P(f,*s1,-dp),P(f,*s0,-dp)],mf)
        rect(f,a,b,u,v,-dp,mg)
    def slab(f,a,b,z0,z1,o,m):
        q([P(f,a,z0,o),P(f,b,z0,o),P(f,b,z1,o),P(f,a,z1,o)],m);q([P(f,a,z1,o),P(f,b,z1,o),P(f,b,z1,0),P(f,a,z1,0)],m);q([P(f,a,z0,0),P(f,b,z0,0),P(f,b,z0,o),P(f,a,z0,o)],m);q([P(f,a,z0,0),P(f,a,z0,o),P(f,a,z1,o),P(f,a,z1,0)],m);q([P(f,b,z0,o),P(f,b,z0,0),P(f,b,z1,0),P(f,b,z1,o)],m)
    glass=None
    if roof:
        n=max(1,round(h/max(fl,.42)));fh=h/n
        for fi,f in enumerate(faces(x,y)):
            L=f[3];rect(f,0,L,-1,0,0,5);m=max(2,round(L/.42));cw=L/m;door=int(r.integers(m)) if fi in(0,2) else -1
            for k in range(n):
                for i in range(m):
                    a0,a1=i*cw,(i+1)*cw;z0,z1=k*fh,(k+1)*fh;ww=min(.21,cw*.5);c=(a0+a1)/2
                    if k==0 and i==door:hole(f,a0,a1,z0,z1,c-.085,c+.085,z0+.02,z0+min(.40,fh*.82),.03,4,6)
                    else:
                        u,v=z0+fh*.34,z0+fh*.80;hole(f,a0,a1,z0,z1,c-ww/2,c+ww/2,u,v,.03,2,6)
                        g=.016;rect(f,c-g/2,c+g/2,u,v,-.02,6);rect(f,c-ww/2,c+ww/2,(u+v)/2-g/2,(u+v)/2+g/2,-.02,6);slab(f,c-ww/2-.02,c+ww/2+.02,u-.03,u,.025,6)
                        if k and zlib.crc32(name.encode())%2:[rect(f,s-.03,s+.03,u,v,.006,4) for s in(c-ww/2-.035,c+ww/2+.035)]
        o=.11;R_=h+rh*d;e=h-.06;th=.05
        for s in(-1,1):
            A=[(-x-o,s*(y+o),e),(x+o,s*(y+o),e),(x+o,0,R_),(-x-o,0,R_)];A=A if s<0 else A[::-1];q(A,1);q([(a,b,c-th) for a,b,c in A[::-1]],6);q([(-x-o,s*(y+o),e-th),(x+o,s*(y+o),e-th),(x+o,s*(y+o),e),(-x-o,s*(y+o),e)][::1 if s<0 else -1],6)
            for xe in(-x-o,x+o):q([(xe,s*(y+o),e-th),(xe,0,R_-th),(xe,0,R_),(xe,s*(y+o),e)],6)
        for xe in(-x,x):q([(xe,-y,h),(xe,y,h),(xe,0,R_-.05)],0)
        box(-x-o,x+o,-.025,.025,R_-.02,R_+.022,5);cx=x*r.choice((-.55,.5));cy=-y*.35;zc=h+rh*(d/2-abs(cy))*2*.5;box(cx-.07,cx+.07,cy-.07,cy+.07,zc-.2,R_+.14,7);box(cx-.085,cx+.085,cy-.085,cy+.085,R_+.14,R_+.17,5)
        if w>1.35 and r.random()<.7:   # porch
            f=faces(x,y)[0];a=w*.28;slab(f,a,a+.5,h*.46,h*.46+.03,.26,1);[box(P(f,a+t,0,.23)[0]-.012,P(f,a+t,0,.23)[0]+.012,-y-.24,-y-.216,-.1,h*.46,6) for t in(.04,.46)]
    else:
        k_=zlib.crc32(name.encode());sl=h/max(w,d);style=(('glass','deco','ribbon','glass','grid') if sl>2.1 else ('grid','ribbon','grid','glass','grid'))[k_%5]
        if h<1.7*fl:style='grid'
        tiers=[(x,y,0,h)]
        if style=='deco':tiers=[(x,y,0,h*.62),(x*.80,y*.80,h*.62,h*.86),(x*.54,y*.54,h*.86,h)]
        elif style=='glass' and sl>3.2 and k_%3==0:tiers=[(x,y,0,h*.80),(x*.78,y*.9,h*.80,h)]
        glass=GL[(k_//7)%5]
        for ti,(X,Y,z0_,z1_) in enumerate(tiers):
            n=max(1,round((z1_-z0_)/fl));fh=(z1_-z0_)/n
            for fi,f in enumerate(faces(X,Y)):
                L=f[3]
                if ti==0:rect(f,0,L,-1,0,0,5)
                m=max(2,round(L/(.20 if style in('glass','deco') else .29)));cw=L/m;bal=(style=='grid' and fh*n>1.2 and k_%2==0)
                for k in range(n):
                    z0,z1=z0_+k*fh,z0_+(k+1)*fh;shop=ti==0 and k==0 and h>1.
                    if shop:rect(f,0,L,z0,z0+fh*.10,0,5);rect(f,0,L,z0+fh*.10,z0+fh*.82,-.0,2);rect(f,0,L,z0+fh*.82,z1,0,0);slab(f,0,L,z0+fh*.80,z0+fh*.88,.07,4);[slab(f,i*cw-.012 if i else 0,i*cw+.012,z0,z0+fh*.82,.012,5) for i in range(m)];continue
                    if style=='glass':
                        for i in range(m):rect(f,i*cw,(i+1)*cw,z0+fh*.20,z1,0,3)
                        rect(f,0,L,z0,z0+fh*.20,.0,8);slab(f,0,L,z0+fh*.18,z0+fh*.22,.008,5)
                    elif style=='ribbon':
                        rect(f,0,L,z0,z0+fh*.42,0,0);rect(f,0,L,z0+fh*.96,z1,0,0)
                        for i in range(m):rect(f,i*cw,(i+1)*cw,z0+fh*.42,z0+fh*.96,-.03,2)
                        slab(f,0,L,z0+fh*.38,z0+fh*.44,.02,0)
                    else:
                        for i in range(m):
                            a0,a1=i*cw,(i+1)*cw;c=(a0+a1)/2;ww=cw*(.56 if style=='deco' else .62);hole(f,a0,a1,z0,z1,c-ww/2,c+ww/2,z0+fh*.24,z0+fh*.84,.03,2,0)
                            if bal and (i+fi)%3==1:slab(f,a0+.02,a1-.02,z0+fh*.06,z0+fh*.13,.13,0);rect(f,a0+.02,a1-.02,z0+fh*.13,z0+fh*.42,.13,8)
                            elif style=='grid' and (i*7+k*5+k_)%11==0:slab(f,c-.045,c+.045,z0+fh*.08,z0+fh*.20,.05,5)
                if style=='glass':[slab(f,max(0,i*cw-.009),min(L,i*cw+.009),z0_+(fh if ti==0 else 0),z1_,.022,5) for i in range(m+1)]
                if style=='deco':[slab(f,max(0,i*cw-.03),min(L,i*cw+.03),z0_+(fh if ti==0 else 0),z1_+.05,.028,0) for i in range(0,m+1)]
            q([(-X,-Y,z1_),(X,-Y,z1_),(X,Y,z1_),(-X,Y,z1_)],9);pw,ph=.035,.085
            for a in((-X,X,-Y,-Y+pw),(-X,X,Y-pw,Y),(-X,-X+pw,-Y,Y),(X-pw,X,-Y,Y)):box(*a,z1_,z1_+ph,5 if style=='glass' else 0)
        X,Y,_,zt=tiers[-1];a=X*r.uniform(.35,.55);b=Y*r.uniform(.35,.55);ox,oy=r.uniform(-.25,.25)*X,r.uniform(-.25,.25)*Y;box(ox-a,ox+a,oy-b,oy+b,zt,zt+.20,5)
        for i in range(int(3+5*min(1,w*d))):u,v=r.uniform(-.78,.78)*X,r.uniform(-.78,.78)*Y;s=r.uniform(.03,.07);box(u-s,u+s,v-s*.8,v+s*.8,zt,zt+r.uniform(.05,.12),5)
        if k_%4==1 and h<4:
            u,v=X*.5,Y*.5;[box(u+i*.07-.008,u+i*.07+.008,v+j*.07-.008,v+j*.07+.008,zt,zt+.16,8) for i in(-1,1) for j in(-1,1)];ng=10;C=[(u+.10*math.cos(i*6.283/ng),v+.10*math.sin(i*6.283/ng)) for i in range(ng)];[q([(*C[i],zt+.16),(*C[(i+1)%ng],zt+.16),(*C[(i+1)%ng],zt+.34),(*C[i],zt+.34)],7) for i in range(ng)];[q([(*C[i],zt+.34),(*C[(i+1)%ng],zt+.34),(u,v,zt+.42)],7) for i in range(ng)]
        if sl>3.4 or (style=='deco' and h>3):H=h*.16;box(ox-.022,ox+.022,oy-.022,oy+.022,zt+.2,zt+.2+H*.55,8);box(ox-.009,ox+.009,oy-.009,oy+.009,zt+.2+H*.55,zt+.2+H,8)
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);br=(138,92,76);lit=LIT[0]
    for a in(('w',wall,.85,0.,'wall'),('r',tuple(.86*c+.14*np.mean(roof)-6 for c in roof) if roof else (120,120,118),.75,0.,'roof'),('g',(20,32,42),.06,0.,'pane'),('c',glass or GL[0],.07,.62,'curtain'),('d',((96,52,40),(52,74,92),(70,88,64),(120,44,40))[zlib.crc32(name.encode())%4],.6,0.,'flat'),('t',(158,156,150),.8,0.,'wall'),('f',(238,236,228),.6,0.,'flat'),('b',br,.9,0.,'wall'),('s',(64,76,84),.35,.4,'flat'),('o',(134,132,126),.95,0.,'wall')):me.materials.append(_mat(*a,lit=lit if a[4] in('pane','curtain') else 0.))
    me.polygons.foreach_set('material_index',np.array(M,'i4'));t=me.attributes.new('rv','FLOAT','FACE');t.data.foreach_set('value',np.array(RV,'f4'));me.update();return me

def cars():
    out=[]
    for i,c in enumerate(((236,236,234),(36,38,42),(176,42,36),(48,84,140),(150,154,158),(214,176,60))):
        V=[];F=[];M=[]
        def b(x,y,z0,z1,tx,ty,m,dx=0.):
            o=len(V);V.extend([(dx+sx*x*(t if k else 1),sy*y*(u if k else 1),z) for k,(z,t,u) in enumerate(((z0,1,1),(z1,tx,ty))) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]);F.extend([(o,o+1,o+5,o+4),(o+1,o+2,o+6,o+5),(o+2,o+3,o+7,o+6),(o+3,o,o+4,o+7),(o+4,o+5,o+6,o+7)]);M.extend([m]*5)
        b(.5,.20,.07,.25,.97,.94,0);b(.29,.18,.25,.40,.72,.86,1,-.04);b(.20,.15,.40,.405,1,1,0,-.04)
        for wx in(-.30,.30):b(.09,.205,0,.17,.8,1,2,wx)
        me=bpy.data.meshes.new(f'car{i}');me.from_pydata(V,[],F)
        for a in(('p',c,.25,.1,'flat'),('g',(16,24,30),.05,0.,'flat'),('k',(18,18,20),.8,0.,'flat')):me.materials.append(_mat(*a))
        me.polygons.foreach_set('material_index',np.array(M,'i4'));me.update();out.append(me)
    return out
