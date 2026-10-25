import bpy, sys, numpy as np
G=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=G)
ob=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]; me=ob.data; me.calc_loop_triangles()
M=np.array(ob.matrix_world); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
tv=np.zeros(len(me.loop_triangles)*3,np.int64); me.loop_triangles.foreach_get('vertices',tv); P=co[tv.reshape(-1,3)]
Nr=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(Nr,axis=1); N=Nr/(A[:,None]+1e-12)
k=np.arange(4000)+0.5; phi=np.arccos(1-2*k/8000); th=np.pi*(1+5**0.5)*k   # hemisphere
D=np.stack([np.cos(th)*np.sin(phi),np.sin(th)*np.sin(phi),np.cos(phi)],1)
big=A>np.percentile(A,80); A=A[big].astype(np.float32); N=N[big].astype(np.float32)
sel=np.random.default_rng(0).choice(len(A),min(40000,len(A)),replace=False,p=A/A.sum()); A=A[sel]; N=N[sel]
def score(D): return np.concatenate([(A[None,:]*np.abs(D[i:i+500].astype(np.float32)@N.T)**16).sum(1) for i in range(0,len(D),500)])
s=score(D); d1=D[s.argmax()]
u=np.cross(d1,[0,0,1.0]); u/=np.linalg.norm(u); v=np.cross(d1,u)
ang=np.linspace(0,np.pi,720,endpoint=False); D2=np.outer(np.cos(ang),u)+np.outer(np.sin(ang),v); s2=score(D2); d2=D2[s2.argmax()]
d3=np.cross(d1,d2)
for d in (d1,d2,d3): print(np.round(d,4), 'extent', np.round((co@d).min(),3), np.round((co@d).max(),3))
np.save('/tmp/claude-0/-home-user-Claude-code-Cloud/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/chiller/axes.npy',np.stack([d1,d2,d3]))
