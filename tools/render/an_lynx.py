import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/home/claude/maxliebscher/animajs/assets/animals-predators.glb')
o=next(o for o in bpy.data.objects if o.name.startswith('lynx'));m=o.data;n=len(m.vertices);v=np.empty(n*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3);m.calc_loop_triangles();f=np.empty(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',f);a=m.attributes['Color'];c=np.empty(len(a.data)*4);a.data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3]
if a.domain=='CORNER':
    li=np.empty(len(m.loops),int);m.loops.foreach_get('vertex_index',li);cc=np.zeros((n,3));cc[li]=c;c=cc
np.savez_compressed('an/lynx.npz',v=v,f=f.reshape(-1,3),c=c);print(n,a.domain)
