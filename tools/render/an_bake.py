"""Sample every animation of the CC0 fur-loop deer and wolf into plain vertex tables."""
import bpy,numpy as np,sys
F='/home/claude/offbyone1/fur-loop/animals/'
for nm,p in(('roe','roe-deer/roe-deer'),('wolf','wolf/wolf')):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=F+p+'.glb');sc=bpy.context.scene
    arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');me=next(o for o in bpy.data.objects if o.type=='MESH' and o.parent==arm);out={}
    m=me.data;m.calc_loop_triangles();n=len(m.vertices);print(nm,n,sc.render.fps,[t.name for t in arm.animation_data.nla_tracks] if arm.animation_data else None)
    fc=np.empty(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',fc);lp=np.empty(len(fc),int);m.loop_triangles.foreach_get('loops',lp);uv=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',uv);out['f']=fc.reshape(-1,3);out['uv']=uv.reshape(-1,2)[lp]
    vg=[g.name for g in me.vertex_groups];W=np.zeros((n,len(vg)),'f4')
    for v in m.vertices:
        for g in v.groups:W[v.index,g.group]=g.weight
    out['w']=W;out['vg']=np.array(vg)
    co=np.empty(n*3);m.vertices.foreach_get('co',co);M=np.array(me.matrix_world);out['rest']=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    ad=arm.animation_data or arm.animation_data_create()
    for t in ad.nla_tracks:t.mute=True
    for a in bpy.data.actions:
        ad.action=a
        try:ad.action_slot=a.slots[0]
        except Exception as e:print(e)
        r=a.frame_range;K=48;V=[]
        for i in range(K):
            f=r[0]+(r[1]-r[0])*i/K;sc.frame_set(int(f),subframe=f-int(f));ob=me.evaluated_get(bpy.context.evaluated_depsgraph_get());q=ob.to_mesh();c=np.empty(len(q.vertices)*3);q.vertices.foreach_get('co',c);M=np.array(ob.matrix_world);V.append(c.reshape(-1,3)@M[:3,:3].T+M[:3,3]);ob.to_mesh_clear()
        V=np.array(V,'f4');out['a_'+a.name]=V;print(a.name,tuple(r),V.shape,'move',np.ptp(V,axis=0).max().round(3),'jump',np.abs(V[0]-V[-1]).max().round(3))
    np.savez_compressed(f'an/{nm}.npz',**out);print(out['rest'].min(0).round(2),out['rest'].max(0).round(2),[i.name+str(tuple(i.size)) for i in bpy.data.images]);
