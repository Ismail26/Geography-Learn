"""Seasons at 45 N (12 months) and the greenhouse-effect town. python land4.py W H SPP OUT scene:value ..."""
import sys,types
from sky2 import *
ARG=sys.argv[1:]
def seasonal(s,leaf,aut,fresh,snow):
    s.sc.cycles.transparent_max_bounces=160
    """repaint the tree materials for the time of year"""
    for me,dec in zip(s.kinds(),(1,1,0,0,1)):
        if dec and leaf==0:
            import bmesh
            lf={i for i,m in enumerate(me.materials) if any(n.type=='HUE_SAT' for n in m.node_tree.nodes)};b_=bmesh.new();b_.from_mesh(me);bmesh.ops.delete(b_,geom=[f for f in b_.faces if f.material_index in lf],context='FACES');b_.to_mesh(me);b_.free()
        for m in me.materials:
            t=m.node_tree;N=t.nodes;L=t.links;hs=next((n for n in N if n.type=='HUE_SAT'),None);b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
            def mixc(src,fac,col):
                x=N.new('ShaderNodeMix');x.data_type='RGBA';L.new(src,x.inputs[6])
                if hasattr(col,'type'):L.new(col,x.inputs[7])
                else:x.inputs[7].default_value=(*col,1)
                if hasattr(fac,'type'):L.new(fac,x.inputs[0])
                else:x.inputs[0].default_value=fac
                return x.outputs[2]
            if hs is None:
                if snow>.02 and dec:
                    g=N.new('ShaderNodeNewGeometry');z=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Normal'],z.inputs[0]);r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.2;r.inputs[2].default_value=.7;r.inputs[4].default_value=.75*snow;L.new(z.outputs[2],r.inputs[0]);src=b.inputs['Base Color'].links[0].from_socket;L.new(mixc(src,r.outputs[0],(.85,.88,.92)),b.inputs['Base Color'])
                continue
            tl=next(n for n in N if n.type=='BSDF_TRANSLUCENT');out=hs.outputs[0]
            if dec:
                oi=N.new('ShaderNodeObjectInfo');cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;P=[(0,(.62,.36,.04)),(.3,(.70,.24,.02)),(.55,(.58,.10,.02)),(.75,(.66,.42,.06)),(1,(.36,.16,.05))]
                e[0].position=0;e[0].color=(*P[0][1],1);e[1].position=1;e[1].color=(*P[4][1],1)
                for p,c in P[1:4]:q=e.new(p);q.color=(*c,1)
                L.new(oi.outputs['Random'],cr.inputs[0]);gi=N.new('ShaderNodeNewGeometry');mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=.45;mr.inputs[4].default_value=1.1;L.new(gi.outputs['Random Per Island'],mr.inputs[0]);sc=N.new('ShaderNodeVectorMath');sc.operation='SCALE';L.new(cr.outputs[0],sc.inputs[0]);L.new(mr.outputs[0],sc.inputs[3])
                if aut>0:out=mixc(out,aut,sc.outputs[0])
                if fresh>0:out=mixc(out,fresh*.6,(.30,.42,.07))
                gt=next(n for n in N if n.type=='MATH');c=[l.to_node for l in gt.outputs[0].links][0];lt=N.new('ShaderNodeMath');lt.operation='LESS_THAN';lt.inputs[1].default_value=leaf;L.new(gi.outputs['Random Per Island'],lt.inputs[0]);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(gt.outputs[0],mu.inputs[0]);L.new(lt.outputs[0],mu.inputs[1]);L.new(mu.outputs[0],c.inputs[0])
            elif snow>.02:
                gi=N.new('ShaderNodeNewGeometry');lt=N.new('ShaderNodeMath');lt.operation='LESS_THAN';lt.inputs[1].default_value=.72*snow;L.new(gi.outputs['Random Per Island'],lt.inputs[0]);out=mixc(out,lt.outputs[0],(.82,.86,.92))
            L.new(out,b.inputs['Base Color']);L.new(out,tl.inputs[0])
MON=[ # snow leaf autumn fresh grass crop ice
(.95,0,0,0,.25,0,1),(1.,0,0,0,.2,0,1),(.62,0,0,0,.25,0,.8),(.10,.10,0,1,.5,.1,0),(0,.62,0,.8,.95,.45,0),(0,1,0,.3,1,.9,0),(0,1,0,.05,.95,1.2,0),(0,1,0,0,.8,2,0),(0,1,.06,0,.75,3,0),(0,.95,.62,0,.72,3,0),(.0,.42,1,0,.5,3,0),(.42,0,0,0,.3,3,.2)]
def season(v,**k):
    i=round(v*12)%12;sn,leaf,aut,fre,gr,crop,ice=MON[i];dec=-23.44*math.cos((v*365+10)/365*2*math.pi);el=45+dec
    s=Scene(el=el,az=112,clouds=.22,sunk=1.55,haze=(206,218,230),**k);X,Y=s.grid(-80,80,-22,190,1150,1450)
    n=fbm(X*.08,Y*.08,6)-.5;h=fbm(X*.028+4,Y*.028,6)*7*sm(2,60,Y)+fbm(X*.7,Y*.7,5)*.12+rid(X*.016+3,Y*.016+1,7)*24*sm(95,180,Y)+sm(16,46,np.abs(X-4))*3.5*sm(6,40,Y);lk=((X-9)/17)**2+((Y-31)/9)**2+n*1.1;h=mix(-1.1,h*.9+.35,sm(.55,1.5,lk));h=erode(h,s.cell,6);sl,_,_=s.slope(h);z=h+n*5
    win=lin((138,122,84));g0=green(X,Y,(74,104,40),(104,124,56));dry=green(X,Y,(140,122,78),(118,104,70));col=bl(dry,g0,np.full(X.shape,gr))
    u=(np.floor(X/15+np.floor(Y/12)*.41)*7+np.floor(Y/12)*3)%5;fd=sm(.45,.50,fbm(X*.022+9,Y*.022,4))*(Y>38)*sm(.5,.35,sl)
    def cr(q):
        a=[lin((104,80,58)),lin((98,132,52)),lin((206,174,84)),lin((172,146,98))];j=min(int(q),2);return a[j]*(1-(q-j))+a[j+1]*(q-j)
    F=np.stack([cr(np.clip(crop+o,0,3)) for o in(0,.25,-.3,0)]+[lin((96,124,50))*(.4+.6*gr)+lin((120,104,70))*.5*(1-gr)])[u.astype(int)%5]*(.75+.5*fbm(X*.8,Y*.8,5)[...,None])*(1+.09*np.sin(X*5+u))[...,None];col=bl(col,F,fd);col=bl(col,rock(X,Y,h),np.maximum(sm(.9,1.4,sl),sm(17,21,z)))
    col=bl(col,lin((168,152,116)),sm(.25,.05,h)*(1-ice*.7))
    line=24-sn*50 if sn>.3 else mix(26,14,min(1,sn*6)) if i in(3,10) else 26
    cov=np.clip(sm(line-2,line+2,z)+(sm(1-sn*1.05-.05,1-sn*1.05+.10,fbm(X*.22,Y*.22,6)*1.25-.12) if sn>.05 else 0),0,1)*sm(2.2,1.2,sl);col=bl(col,np.array([.80,.84,.90]),cov);s.land(h,col,rough=np.where(cov>.5,.55,.92),fine=3,bump=1.1)
    if ice>.5:s.water(h,.0,k=3,wave=.1,ws=.7,rough=.35,col=np.broadcast_to(np.array([.62,.72,.80])*1.,X.shape+(3,))*(.85+.3*fbm(X*.4,Y*.4,5)[...,None]))
    else:s.water(h,.0,deep=(14,50,70),shal=(72,118,112),k=1.1,wave=.3,ws=1.3)
    seasonal(s,leaf,aut,fre,sn)
    r=np.random.default_rng(12);roof=lambda c:tuple(int(a) for a in np.array(c)*(1-min(1,sn*1.4)*.92)+np.array((236,240,246))*min(1,sn*1.4)*.92)
    B=[bld('b0',2.6,1.7,1.5,(228,220,204),roof((150,72,50)),fl=.7),bld('b1',3.6,2.2,1.9,(146,44,36),roof((96,96,100)),fl=1.9),bld('b2',1.7,1.3,1.1,(214,202,176),roof((118,72,54)),fl=.8)]
    G=lambda x,y:h[int(np.clip((y+22)/212*1449,0,1449)),int(np.clip((x+80)/160*1149,0,1149))]
    H_=[(-9,33,0),(-13.5,37,1),(-6,38.5,2),(-20,62,0),(-15,66,2),(-25,68,1),(30,72,0),(35,76,2),(24,78,1),(4,84,0),(9,88,2)]
    for kk in range(3):q=[a for a in H_ if a[2]==kk];s.scatter([B[kk]],[(a,b,G(a,b)) for a,b,_ in q],np.full(len(q),1.5),rot=np.linspace(.2,.7,len(q)),seed=2+kk)
    d=np.min([np.hypot(X-a,Y-b) for a,b,_ in H_],0);w=sm(.52,.62,fbm(X*.045+3,Y*.045+8,5));edge=(np.abs((Y/12)%1-.5)>.47)|(np.minimum(np.abs((X/15+np.floor(Y/12)*.41)%1-.5),.5)>.48);ok=(h>.35)*(d>3.2)*(sl<1.)*(Y>17)
    s.forest(h,ok*np.maximum(w*.75,edge*(Y>38)*.55)*(1-.92*fd*(~edge)),46000,2.5,kinds=(0,1,4),seed=4);s.forest(h,ok*sm(.55,.66,fbm(X*.05+20,Y*.05+3,5))*.8*(1-fd),26000,2.7,kinds=(2,3),seed=9)
    hero=[(-8.6,5.5,8.2,1),(8.8,2.5,8.4,0),(-17,15,7.5,4),(17.5,17,7.6,1),(-3.5,20,4.6,0)]
    for j,(a,b,sz,kd) in enumerate(hero):s.scatter([s.kinds()[kd]],[(a,b,G(a,b)-.1)],np.array([sz]),seed=20+j)
    s.cam((0,-20,4.6),(1,30,6.6),50);s.RK=dict(mist=(60,260),hazemax=.42,ex=.55);return s
def greenhouse(v,**k):
    s=Scene(el=40,az=-108,clouds=0,sunk=1.8,**k);X,Y=s.grid(-110,110,-26,215,1200,1400);n=fbm(X*.05,Y*.05,6)-.5;h=fbm(X*.03+3,Y*.03,6)*3.4-1.2+fbm(X*.8,Y*.8,4)*.10+(rid(X*.014+2.2,Y*.014+.4,8)*30+6)*sm(118,175,Y+n*20);h=h*sm(-26,0,Y+8);h=erode(h,s.cell,5,tal=1.5);sl,_,_=s.slope(h);z=h+n*5
    u=(np.floor(X/13+np.floor(Y/11)*.41)*7+np.floor(Y/11)*3)%5;F=np.stack([lin(c) for c in((126,146,70),(194,176,104),(104,130,60),(150,134,84),(150,162,92))])[u.astype(int)%5]*(.7+.6*fbm(X*.7,Y*.7,5)[...,None]);d=v*.30;gA=tuple(np.array((88,114,52))*(1-d)+np.array((150,134,78))*d);gB=tuple(np.array((124,136,70))*(1-d)+np.array((170,146,86))*d);col=bl(green(X,Y,gA,gB),F,sm(.44,.48,fbm(X*.03+9,Y*.03,4))*sm(110,95,Y));col=bl(col,rock(X,Y,h,.4,(134,126,118),(92,86,82)),np.maximum(sm(.75,1.2,sl),sm(9,13,z)));ln=mix(11.5,20.5,v);col=bl(col,np.array([.84,.87,.92]),sm(ln-1.2,ln+1.6,z+(rid(X*.12,Y*.12,5)-.5)*2)*sm(2.6,1.3,sl));s.land(h,col,fine=2.4,bump=1.2)
    r=np.random.default_rng(6);T=[]
    for i in range(1100):
        x,y=r.normal(6,13),r.uniform(5,48)
        if abs(x-6)<32 and all((x-a)**2+(y-b)**2>5.2 for a,b,_ in T):T.append((x,y,h[int((y+26)/241*1399),int((x+110)/220*1199)]))
    P=np.array(T);nr=np.hypot(P[:,0]-10,(P[:,1]-28)*.8)<9;s.scatter(houses(),P[~nr],np.full((~nr).sum(),.95),seed=2);s.scatter(towers(),P[nr],np.full(nr.sum(),.95),seed=3);dd=cKDTree(P[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1))[0].reshape(X.shape);edge=(np.minimum(np.abs((X/13+np.floor(Y/11)*.41)%1-.5),.5)>.485)|(np.abs((Y/11)%1-.5)>.485);den=sm(.50,.62,fbm(X*.06+3,Y*.06+8,5))*.8*(sl<1.)*(z<10)+edge*.5*(Y<112);s.forest(h,den*(dd>1.6)*(Y>-16),130000,.95,kinds=(0,1,2),seed=4)
    s.cam((0,-30,6.5),(0,72,15),50);s.RK=dict(mist=(60,260),hazemax=.34);return s
if ARG:
    W_,H_2,SP,OUT=int(ARG[0]),int(ARG[1]),int(ARG[2]),ARG[3]
    for a in ARG[4:]:
        n_,v_=a.split(':');fn=f'{OUT}/{n_}_{v_}'
        if os.path.exists(fn+'_m.png') and OUT=='fin':continue
        try:
            q=globals()[n_](float(v_),W=W_,H=H_2,spp=SP);q.render(fn,**getattr(q,'RK',{}))
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',a,flush=True)
