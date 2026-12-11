import sys, os, math, bpy, time
sys.path.insert(0,'/home/user/heb/grape3d')
from lib import *
from mathutils import Vector, Euler
args=sys.argv[sys.argv.index('--')+1:]
OUT=args[0]; FRAMES=[int(x) for x in args[1].split(',')] if args[1]!='all' else None
RES=int(args[2]); SAMP=int(args[3])
os.makedirs(OUT,exist_ok=True)
sc=reset(RES,SAMP)
DUR=6.1; N=int(DUR*FPS)
skin=grape_mat()
g=ellipsoid('grape',1.0,1.22,'Z'); g.data.materials.append(skin)
# stem
bpy.ops.mesh.primitive_cylinder_add(radius=0.045,depth=0.5,location=(0,0,1.45)); st=bpy.context.object
st.data.materials.append(mat('stem',(0.16,0.22,0.06),rough=0.7)); st.parent=g; st.location=(0,0,1.42); st.rotation_euler=(0.15,0,0)
bpy.ops.mesh.primitive_cone_add(radius1=0.18,radius2=0.07,depth=0.18,location=(0,0,1.18)); cn=bpy.context.object
cn.data.materials.append(mat('stem2',(0.18,0.26,0.07),rough=0.7)); cn.parent=g; cn.location=(0,0,1.17)
# background grapes (bokeh)
bg=[]
for (x,y,z,s) in [(-3.2,7,0.2,1.0),(3.4,8,-0.2,1.0),(-5.5,11,1.6,1.0),(5.2,12,1.9,1.0)]:
    o=ellipsoid('bg',1.0,1.22,'Z'); o.location=(x,y,z); o.scale=(s,s,s); o.data.materials.append(skin); o.visible_shadow=False; bg.append(o)
shadow_catcher(-1.25)
area_light((4,-4,6),1600,5)
area_light((-5,-3,3),600,5,color=(0.85,0.93,1))
area_light((0,5,4),900,3)   # rim
cam=camera((0,-7.5,1.0),(0,0,0.1),lens=55)
cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=0.35
dof_t=bpy.data.objects.new('dt',None); bpy.context.collection.objects.link(dof_t); cam.data.dof.focus_object=dof_t
def frame(f):
    t=f/FPS
    s=back_out(min(1,t/0.55)); g.scale=(s,s,s)
    g.rotation_euler=(0.18*math.sin(t*1.3),0.12*math.sin(t*0.9),math.radians(35*t))
    g.location=(0,0,0.08*math.sin(t*2.2))
    k=1-0.18*ease(t/DUR)
    cam.location=Vector((0.6*math.sin(t*0.4),-7.5*k,1.0+0.3*ease(t/DUR)))
    d=Vector((0,0,0.1))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    dof_t.location=g.location
fl=FRAMES if FRAMES is not None else range(N)
for f in fl:
    frame(f); sc.render.filepath=f'{OUT}/{f:04d}.png'
    t0=time.time(); bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t0,1),flush=True)
