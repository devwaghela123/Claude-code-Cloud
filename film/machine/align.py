"""Rigidly re-orient the scanned model (one rotation + centring for the whole object: no part moves relative to another):
width along X, depth along Y, height along Z, standing on z=0. Saves chiller_aligned.blend."""
import bpy, sys, numpy as np, mathutils
G=sys.argv[-1]; D='/tmp/claude-0/-home-user-Claude-code-Cloud/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/chiller/'
d1,d2,d3=np.load(D+'axes.npy')
R=np.stack([d3,d1,-d2])                      # rows: new X, Y, Z in old coordinates
if np.linalg.det(R)<0: R[0]*=-1
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=G)
ob=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
ob.parent=None
mw=np.array(ob.matrix_world)
T=np.eye(4); T[:3,:3]=R
new=T@mw
ob.matrix_world=mathutils.Matrix(new.tolist())
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
co=np.zeros(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
mn,mx=co.min(0),co.max(0); c=(mn+mx)/2; c[2]=mn[2]
co-=c; ob.data.vertices.foreach_set('co',co.ravel()); ob.data.update()
print('dims',np.round(co.max(0)-co.min(0),4))
for o in list(bpy.context.scene.objects):
    if o is not ob: bpy.data.objects.remove(o)
ob.name='AVITOR_unit'
bpy.ops.wm.save_as_mainfile(filepath=D+'chiller_aligned.blend')
