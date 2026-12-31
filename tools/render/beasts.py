"""Moving savanna animals. Gazelles and jackals are the CC0 fur-loop deer and wolf (skeletons and motion by Quaternius, CC0), repainted; the leopard is reshaped from animaJS's MIT-licensed lynx."""
from land9 import *
TX='/home/claude/offbyone1/fur-loop/animals/'
def kab(A,B):
    a,b=A.mean(0),B.mean(0);U,_,Vt=np.linalg.svd((A-a).T@(B-b));d=np.sign(np.linalg.det(Vt.T@U.T));R=Vt.T@np.diag([1,1,d])@U.T;return R,b-R@a
def samp(V,ph):
    k=(ph%1)*len(V);i=int(k)%len(V);f=k-int(k);return V[i]*(1-f)+V[(i+1)%len(V)]*f
def subd(f,n,uv=None):
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);ue,iv=np.unique(e,axis=0,return_inverse=True);iv=iv.ravel();m=len(f);a,b,d=n+iv[:m],n+iv[m:2*m],n+iv[2*m:];F=np.concatenate([np.stack([f[:,0],a,d],1),np.stack([a,f[:,1],b],1),np.stack([d,b,f[:,2]],1),np.stack([a,b,d],1)])
    if uv is None:return F,ue,None
    u=uv.reshape(-1,3,2);p,q,r=u[:,0],u[:,1],u[:,2];x,y,z=(p+q)/2,(q+r)/2,(r+p)/2;return F,ue,np.concatenate([np.stack([p,x,z],1),np.stack([x,q,y],1),np.stack([z,y,r],1),np.stack([x,y,z],1)]).reshape(-1,2)
def smooth(V,f,ue):
    """new points pushed out a little so facets round off"""
    fn=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]);N=np.zeros_like(V)
    for i in range(3):np.add.at(N,f[:,i],fn)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;a,b=ue.T;M=(V[a]+V[b])/2;d=V[b]-V[a];M=M+.125*((d*N[a]).sum(1,keepdims=True)*N[a]*1.-(d*N[b]).sum(1,keepdims=True)*N[b])*1.;return np.concatenate([V,M])
class Beast:
    """V(phase) gives posed vertices, head toward +x"""
    def __init__(s,kind,lv=2):
        s.kind=kind;s.lv=lv
        if kind=='leopard':return s.cat()
        z=np.load(f'an/{"roe" if kind=="gazelle" else "wolf"}.npz',allow_pickle=True);s.f=z['f'];s.uv=z['uv'];vg=list(z['vg']);W=z['w'];g=lambda *k:W[:,[i for i,n in enumerate(vg) if any(q in n for q in k)]].sum(1);s.head=g('Head');s.ear=g('Ear');s.neck=g('Neck');s.leg=g('Leg','FF','IK');s.tail=g('Tail');s.shoulder=g('Shoulder','UpperLeg','BackLeg');T=lambda v:np.stack([-v[...,1],v[...,0],v[...,2]],-1);s.rest=T(z['rest']);s.an={k[2:]:T(z[k]) for k in z.files if k.startswith('a_')};s.vg=vg;s.W=W
        s.r00=s.rest.copy();s.er=[]
        s.sb=[]
        for _ in range(lv):
            f0=s.f;F_,ue,uv=subd(s.f,len(s.rest),s.uv);s.sb.append((f0,ue));av=lambda q:np.concatenate([q,(q[ue[:,0]]+q[ue[:,1]])/2]);s.rest=smooth(s.rest,f0,ue);s.f,s.uv=F_,uv;s.head,s.neck,s.leg,s.tail,s.shoulder=map(av,(s.head,s.neck,s.leg,s.tail,s.shoulder));s.ear=av(s.ear)
        n_base=len(W)
        for sd in('.L','.R'):
            w=W[:,[i for i,n in enumerate(vg) if n.startswith('Ear') and n.endswith(sd)]].sum(1);b=W[:,vg.index('Ear1'+sd)]>.45;b=b if b.any() else w>.3;s.er.append((w,b))
        x,y,h=s.rest.T;n=fbm(x*9+3,h*9+y*4,4)-.5;L=lambda c:lin(c)
        if kind=='gazelle':
            body=1-np.clip(s.head+s.ear+s.neck*.9,0,1);low=np.clip(s.leg,0,1)*sm(.50,.40,h);c=np.broadcast_to(L((168,116,64)),(len(x),3)).copy();c=lay(c,(122,80,44),sm(.70,.78,h)*body*.55);bel=sm(.556,.548,h+n*.012)*body*sm(.36,.42,h)*sm(.30,.26,np.abs(x+.03));c=lay(c,(246,238,222),bel);st=np.exp(-((h+n*.012-.577-.05*x)/.017)**2)*body*sm(.27,.22,np.abs(x+.01))*(np.abs(y)>.05);c=lay(c,(40,26,18),st*.95);c=lay(c,(246,238,222),sm(-.33,-.36,x)*(1-s.tail)*sm(.42,.48,h)*sm(.70,.64,h));c=lay(c,(30,22,18),sm(.3,.6,s.tail));c=lay(c,(206,160,108),low*.6);c=lay(c,(244,234,214),s.neck*sm(.05,.0,x-(.30+.35*(h-.6)))*0);hh=s.head;c=lay(c,(240,226,200),hh*np.exp(-((np.abs(y)-.034)/.012)**2)*.75);c=lay(c,(62,40,28),hh*np.exp(-((np.abs(y)-.055)/.010)**2)*sm(.50,.56,x)*.8);s.base=(TX+'roe-deer/roe-deer-red-brown.png',.085)
        else:
            c=np.broadcast_to(L((150,106,64)),(len(x),3)).copy();bd=1-np.clip(s.head+s.ear,0,1);c=lay(c,(214,190,156),sm(.50,.42,h)*bd*(s.leg<.4)*.9);c=lay(c,(156,104,60),np.clip(s.leg,0,1)*.8);top=sm(.66,.735,h+n*.10+.02*np.abs(x))*bd*(1-s.tail);c=lay(c,(38,34,32),top*.92);sv=sm(.52,.70,vn(x*16,h*70+y*90)*.75+.25*vn(x*60,h*60))*top;c=lay(c,(206,200,190),sv*.75);c=lay(c,(46,38,32),s.tail*sm(-.62,-.80,x));c=lay(c,(158,108,62),s.head*.7);c=lay(c,(230,212,184),s.head*sm(.64,.60,h)*.8);s.base=(TX+'wolf/wolf-grey.png',.13)
        s.col=c;s.horns() if kind=='gazelle' else None
    def horns(s):
        hv=s.head>.9;H=s.rest[hv];mid=H[np.abs(H[:,1])<.03];top=mid[np.argmax(mid[:,2]-.25*np.abs(mid[:,0]-np.median(mid[:,0])))];V=[];F=[];C=[]
        for sg in(1,-1):
            o=len(V);n=26;p=np.array([top[0]-.012,sg*.020,top[2]-.018])
            for i in range(n):
                t=i/(n-1);q=p+np.array([-.085*math.sin(t*2.4)-.02*t,sg*(.012+.034*math.sin(t*2.2)),.265*t]);r=.0125*(1-t)**.62*(1+.13*(1 if i%2 else -1)*(t<.75))+.0012
                for a in range(8):V.append(q+r*np.array([math.cos(a*.785),math.sin(a*.785),0]));C.append(lin((52,42,34)))
            for i in range(n-1):
                for a in range(8):A=o+i*8+a;B=o+i*8+(a+1)%8;F+=[(A,B,B+8),(A,B+8,A+8)]
        s.hV,s.hF,s.hC=np.array(V),np.array(F),np.array(C);s.hv=hv
    def pose(s,act,ph):
        if s.kind=='leopard':return s.catpose(ph)
        v=samp(s.an[act],ph).copy()
        if s.kind=='jackal':r0=s.r00;tp=r0[:,0]<r0[:,0].min()+.05;c=v[tp].mean(0);v[tp]=c+(v[tp]-c)*.15
        for w,b in s.er:
            c=v[b].mean(0);k={'gazelle':.92,'jackal':1.5}[s.kind];v=v+(v-c)*(k-1)*np.clip(w,0,1)[:,None]
        for f0,ue in s.sb:v=smooth(v,f0,ue)
        if s.kind=='gazelle':R,t=kab(s.rest[s.hv],v[s.hv]);v=np.concatenate([v,s.hV@R.T+t]);v[:,1]*=.92
        else:v[:,1]*=.86
        return v*s.scale
    scale=1.
    # ---- leopard: the lynx, stretched, lower on the leg, without ear tufts, and given a long tail
    def cat(s):
        z=np.load('an/lynx.npz');v=z['v'].copy();f=z['f'];c0=z['c'];x,y,h=v.T.copy();hd=sm(.26,.36,x)*sm(-.12,-.02,h);h2=np.where((h>.205)&(x>.25),.205+(h-.205)*.10,h);h2=np.where(h2<-.10,-.10+(h2+.10)*.80,h2);x2=np.where(x<.28,.28+(x-.28)*1.16,x);y2=y*(1-.12*hd);keep=~((x<-.415)&(h>-.06));wh=np.ptp(c0,axis=1)*0>1
        v=np.stack([x2,y2,h2],1);v[:,2]=v[:,2]-.03*hd;kf=keep[f].all(1);f=f[kf];u=np.unique(f);re=-np.ones(len(v),int);re[u]=np.arange(len(u));v=v[u];f=re[f];c0=c0[u];s.n0=len(v);s.hd=sm(.20,.36,v[:,0])*sm(-.20,-.06,v[:,2])
        # one round of subdivision so the spots are crisp
        e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);ue,iv=np.unique(e,axis=0,return_inverse=True);iv=iv.ravel();m=len(f);a=len(v)+iv[:m];b=len(v)+iv[m:2*m];d=len(v)+iv[2*m:];s.ue=ue;v2=np.concatenate([v,v[ue].mean(1)]);f=np.concatenate([np.stack([f[:,0],a,d],1),np.stack([a,f[:,1],b],1),np.stack([d,b,f[:,2]],1),np.stack([a,b,d],1)]);c0=np.concatenate([c0,c0[ue].mean(1)]);s.r0=v2;s.hd=np.concatenate([s.hd,s.hd[ue].mean(1)])
        s.nt=40;s.nr=14;T=[];C=[];x,y,h=v2.T;L=(214,158,88);c=np.broadcast_to(lin((176,126,66)),(len(x),3)).copy();c=lay(c,(138,92,48),sm(.06,.14,h)*.5);c=lay(c,(230,214,184),sm(-.125,-.17,h)*(np.abs(y)<.07)*(np.abs(x+.05)<.34));c=lay(c,(238,226,200),s.hd*sm(-.03,-.075,h)*sm(.30,.40,x)*.95);leg=sm(-.14,-.20,h);c=lay(c,(214,176,120),leg*.5)
        r=np.random.default_rng(3);S=v2[r.permutation(len(v2))];o=[];tr=None
        gap=np.where(S[:,0]>.24,.020,np.where(S[:,2]<-.17,.034,.047))
        P=np.zeros((0,3));G=[]
        for q,g in zip(S,gap):
            if len(P)==0 or (np.linalg.norm(P-q,axis=1)>np.maximum(g,0)).all():P=np.vstack([P,q])
            if len(P)>1500:break
        d,ix=cKDTree(P).query(v2);sz=np.where(P[:,0]>.24,.0062,np.where(P[:,2]<-.17,.011,.0172))[ix];ang=np.arctan2(h-P[ix,2],x-P[ix,0]);ros=(sz>.015);w=.0030*(fbm(x*70,h*70+y*50,3)-.5)*2;brk=(np.sin(ang*3+ix*1.7)>-.62);bl_=sm(-.185,-.15,h)*(sz>0);ring=sm(.0050,.0030,np.abs(d+w-.0145))*brk;c=lay(c,(142,90,44),ros*sm(.0125,.010,d)*.75);c=lay(c,(26,19,15),np.where(ros,ring,sm(sz,sz*.72,d+w)))
        tex=np.clip(c0.mean(1)/.35,.0,1);fc=(s.hd>.6)&(x>.40);dark=sm(.035,.015,c0.mean(1))*(s.hd>.6)*(x>.43);c=lay(c,(24,18,16),dark);nose=(x>x.max()-.018)&(np.abs(y)<.02);c=lay(c,(120,70,62),nose);s.fv=f;
        tc=[]
        for i in range(s.nt):
            t=i/(s.nt-1);k=(t*17)%1;col=lin((198,146,84)) if t<.96 else lin((28,20,16));col=lin((30,22,18)) if (k<.38 and t>.42) else col
            for a in range(s.nr):sp=(vn(np.array(a*1.9),np.array(i*.9))>.62) and t<=.42;tc.append(lin((30,22,18)) if sp else (lin((236,224,200)) if (a in(9,10,11) and t<.9 and t>.3) else col))
        n0=len(v2);TF=[]
        for i in range(s.nt-1):
            for a in range(s.nr):A=n0+i*s.nr+a;B=n0+i*s.nr+(a+1)%s.nr;TF+=[(A,B,B+s.nr),(A,B+s.nr,A+s.nr)]
        s.f=np.concatenate([f,np.array(TF)]);s.col=np.concatenate([c,np.array(tc)]);s.base=None;s.scale=1.12
    def catpose(s,ph):
        w=2*math.pi*ph;v=s.r0.copy();x,y,h=v.T;br=1+.018*math.sin(w*2)*np.exp(-((x-.02)/.22)**2)*(h>-.2);v[:,1]=y*br;look=.55*math.sin(w)+.12*math.sin(2*w);dip=.05*math.sin(w+1.);a=look*s.hd;p=np.array([.24,0,-.02]);X,Y=v[:,0]-p[0],v[:,1];v[:,0],v[:,1]=p[0]+X*np.cos(a)-Y*np.sin(a),X*np.sin(a)+Y*np.cos(a);v[:,2]-=dip*s.hd*(v[:,0]-p[0]);p=np.array([-.52,0,.055]);T=[];pit=-.35;yaw=math.pi;st=.80/s.nt
        for i in range(s.nt):
            t=i/(s.nt-1);d=np.array([math.cos(yaw)*math.cos(pit),math.sin(yaw)*math.cos(pit),math.sin(pit)]);n1=np.cross(d,(0,0,1));n1/=np.linalg.norm(n1);n2=np.cross(n1,d);r=.040*(1-.30*t)*(1 if t<.95 else math.sqrt(max(0,1-((t-.95)/.05)**2))+.05)
            for a in range(s.nr):an=a/s.nr*2*math.pi;T.append(p+r*(n1*math.cos(an)+n2*math.sin(an)))
            p=p+d*st;pit+=(-1.35 if t<.30 else 3.6*sm(.45,.95,t))*st*1.6;yaw+=(1.5*math.sin(w-t*3.2)*t+.9*math.sin(2*w-t*4)*t**2)*st*1.5
        return np.concatenate([v,np.array(T)])*s.scale
def fur(s,o,n,ln,rad=.0011):
    md=o.modifiers.new('h','PARTICLE_SYSTEM');p=md.particle_system.settings;p.type='HAIR';p.count=n;p.hair_length=ln;p.use_advanced_hair=True;p.hair_step=3;p.render_step=3;p.root_radius=1.;p.tip_radius=.15;p.radius_scale=rad*.55;p.normal_factor=.0025;p.factor_random=.002;p.material=1
    try:p.tangent_factor=.012
    except Exception:pass
def make(s,B,name='beast',hair=0,hl=.010):
    V=B.pose(*{'gazelle':('Idle',0.),'jackal':('Walk',0.),'leopard':('',0.)}[B.kind]);F=B.f;C=B.col
    if B.kind=='gazelle':F=np.concatenate([F,B.hF+len(B.rest)]);C=np.concatenate([C,B.hC])
    me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],F.tolist());me.shade_smooth();a=me.color_attributes.new(name='col',type='FLOAT_COLOR',domain='CORNER');a.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1))],1)[F.ravel()].astype('f4').ravel());me.color_attributes.active_color=a
    m=bpy.data.materials.new('beast');t=nt(m);N=t.nodes;L=t.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.72;b.inputs['Specular IOR Level'].default_value=.22;q=N.new('ShaderNodeAttribute');q.attribute_name='col'
    if B.base:
        uv=me.uv_layers.new(name='uv');u=np.zeros((len(F)*3,2));u[:len(B.uv)]=B.uv;uv.data.foreach_set('uv',u.ravel());im=N.new('ShaderNodeTexImage');im.image=bpy.data.images.load(B.base[0],check_existing=True);bw=N.new('ShaderNodeRGBToBW');L.new(im.outputs[0],bw.inputs[0]);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=B.base[1]*1.7;mr.inputs[3].default_value=.06;mr.inputs[4].default_value=1.05;L.new(bw.outputs[0],mr.inputs[0]);mx=N.new('ShaderNodeVectorMath');mx.operation='SCALE';L.new(q.outputs['Color'],mx.inputs[0]);L.new(mr.outputs[0],mx.inputs[3]);
        if B.kind=='gazelle':hz=me.attributes.new('hz','FLOAT','POINT');hz.data.foreach_set('value',np.concatenate([np.ones(len(B.rest)),np.zeros(len(B.hV))]).astype('f4'));h=N.new('ShaderNodeAttribute');h.attribute_name='hz';mm=N.new('ShaderNodeMix');mm.data_type='RGBA';L.new(h.outputs['Fac'],mm.inputs[0]);L.new(q.outputs['Color'],mm.inputs[6]);L.new(mx.outputs[0],mm.inputs[7]);L.new(mm.outputs[2],b.inputs['Base Color'])
        else:L.new(mx.outputs[0],b.inputs['Base Color'])
    else:
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=95;n.inputs['Detail'].default_value=4;co=N.new('ShaderNodeTexCoord');L.new(co.outputs['Object'],n.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=.72;mr.inputs[4].default_value=1.2;L.new(n.outputs[0],mr.inputs[0]);mx=N.new('ShaderNodeVectorMath');mx.operation='SCALE';L.new(q.outputs['Color'],mx.inputs[0]);L.new(mr.outputs[0],mx.inputs[3]);L.new(mx.outputs[0],b.inputs['Base Color'])
    me.materials.append(m);o=bpy.data.objects.new(name,me);s.sc.collection.objects.link(o)
    if hair:fur(s,o,hair,hl)
    return o
def setv(o,V):o.data.vertices.foreach_set('co',V.astype('f4').ravel());o.data.update()

GZ=[(-1.45,2.7,'Eating',.0,.45,1.),(1.0,3.0,'Idle_2',.3,2.75,1.03),(-3.6,4.9,'Idle',.1,.25,1.),(2.5,6.0,'Eating',.55,3.45,1.),(-5.6,6.6,'Eating',.3,2.7,.97),(-.6,8.0,'Eating',.75,.35,1.02)]
JP=lambda u:(-4.9+9.6*u,-2.0-.95*float(sm(.2,2.2,-4.9+9.6*u)))
JO=((0.,0.),(.86,.45))
def herd(s,G,stage,near,far,cat,jk):
    r=np.random.default_rng(7);s.act=[]
    def add(b,act,ph,x,y,rz,sc=1.,fn=None):o=make(s,b);o.rotation_euler=(0,0,rz);o.scale=(sc,)*3;o.location=(x,y,G(x,y));s.act.append((o,b,act,ph,fn))
    for x,y,a,p,z,k in GZ:add(near,a,p,x,y,z,k)
    P=[g[:2] for g in GZ]
    for _ in range(400):
        x,y=r.uniform(-15,14),r.uniform(10,40)
        if len(P)<27 and all(math.hypot(x-q[0],y-q[1])>2.0 for q in P):P.append((x,y));add(far,r.choice(['Eating','Eating','Idle','Idle_2']),r.random(),x,y,r.uniform(0,6.28),r.uniform(.92,1.06))
    if stage>1:
        for off,ph in JO:add(jk,'Walk',ph,-4.9,-2.,0.,1.,lambda t,off=off:JP((t+off)%1))
        add(jk,'Idle',.2,-2.55,-3.3,.5)
    if stage>2:o=make(s,cat);o.rotation_euler=(0,0,2.92);o.location=(3.42,-1.36,G(3.3,-1.4)+1.27);s.act.append((o,cat,'',0.,None))
def tick(s,G,i,K):
    t=i/K
    for o,b,act,ph,fn in s.act:
        n={'Eating':1,'Idle':2,'Idle_2':2,'Walk':4,'':1}[act]
        if fn:
            x,y=fn(t);x2,y2=fn(t+.004);o.location=(x,y,G(x,y));n=8;o.rotation_euler=(0,0,math.atan2(y2-y,x2-x) if x2>x else 0)
        setv(o,b.pose(act,ph+n*t))
