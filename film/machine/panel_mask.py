"""Exact panel mask from the geometry: triangles lying on the housing's outer planes (sides, back, top, front around the
fan) are rasterised into UV space -> panel_mask.png (2048). Also reports the fan disc (dark front triangles near the top)."""
import bpy, sys, numpy as np, cv2
R=2048
bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/-home-user-Claude-code-Cloud/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/chiller/chiller_aligned.blend')
ob=bpy.data.objects['AVITOR_unit']
me=ob.data; me.calc_loop_triangles()
M=np.array(ob.matrix_world)
co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); co=co@M[:3,:3].T+M[:3,3]
nt=len(me.loop_triangles)
tv=np.zeros(nt*3,np.int64); me.loop_triangles.foreach_get('vertices',tv); tv=tv.reshape(-1,3)
tl=np.zeros(nt*3,np.int64); me.loop_triangles.foreach_get('loops',tl); tl=tl.reshape(-1,3)
uv=np.zeros(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
P=co[tv]; C=P.mean(1); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
mn,mx=co.min(0),co.max(0); print('bbox',mn,mx)
tol=0.02
panel=np.zeros(nt,bool)
for ax in range(3):
    for side,val in ((-1,mn[ax]),(1,mx[ax])):
        on=(np.abs(C[:,ax]-val)<tol)&(np.abs(N[:,ax])>0.75)
        panel|=on
np.save(sys.argv[-2] if False else '/tmp/claude-0/-home-user-Claude-code-Cloud/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/chiller/tri_centers.npy',C)
U=uv[tl]; U=np.stack([U[...,0]*R,(1-U[...,1])*R],-1).astype(np.int32)
mask=np.zeros((R,R),np.uint8)
cv2.fillPoly(mask,list(U[panel]),255)
# the fan: dark front-facing triangles in the upper front, within the panel recess
import cv2 as _c
tex=_c.imread('/tmp/claude-0/-home-user-Claude-code-Cloud/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/chiller/tex1.png')
uvc=uv[tl].mean(1); px=np.clip((uvc[:,0]*1024).astype(int),0,1023); py=np.clip(((1-uvc[:,1])*1024).astype(int),0,1023)
Lum=tex[py,px].mean(1)
fan=(C[:,1]<mn[1]+0.12)&(C[:,2]>0.45)&(Lum<70)&(np.abs(N[:,1])>0.5)
fc=C[fan]; print('fan tris',fan.sum(),'center',np.round(np.median(fc,0),4),'x range',np.round(np.percentile(fc[:,0],[2,98]),3),'z range',np.round(np.percentile(fc[:,2],[2,98]),3),'y range',np.round(np.percentile(fc[:,1],[2,98]),3))
cv2.imwrite('/tmp/claude-0/-home-user-Claude-code-Cloud/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/chiller/panel_mask.png',mask)
print('triangles',nt,'panel tris',panel.sum())
