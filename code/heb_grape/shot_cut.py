import sys, os, math, bpy, bmesh
sys.path.insert(0,'/home/user/heb/grape3d')
from lib import *
from mathutils import Vector, Euler
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else '/home/user/heb/grape3d/out/cut'
FRAMES=[int(x) for x in args[1].split(',')] if len(args)>1 and args[1]!='all' else None
RES=int(args[2]) if len(args)>2 else 960
SAMP=int(args[3]) if len(args)>3 else 20
TOMATO=('tomato' in OUT)
os.makedirs(OUT,exist_ok=True)
sc=reset(RES,SAMP)
DUR=12.2 if not TOMATO else 3.6
N=int(DUR*FPS)

# board
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-1.15)); board=bpy.context.object
board.scale=(8.5,5.6,0.3)
bev=board.modifiers.new('b','BEVEL'); bev.width=0.12; bev.segments=6
wood=mat('wood',(0.62,0.40,0.20),rough=0.55)
nt=wood.node_tree; b=nt.nodes['Principled BSDF']
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(0.35,5,5)
wv=nt.nodes.new('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.inputs['Scale'].default_value=4; wv.inputs['Distortion'].default_value=4; wv.inputs['Detail'].default_value=6; wv.inputs['Detail Scale'].default_value=2
rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(0.60,0.39,0.20,1); rp.color_ramp.elements[1].color=(0.74,0.53,0.31,1)
nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],wv.inputs['Vector'])
nt.links.new(wv.outputs['Fac'],rp.inputs['Fac']); nt.links.new(rp.outputs['Color'],b.inputs['Base Color'])
board.data.materials.append(wood)
shadow_catcher(-1.31)

# fruit
if TOMATO:
    skin=mat('tom',(0.75,0.04,0.02),rough=0.18,sss=0.25,coat=0.8)
    fl=mat('tflesh',(0.85,0.18,0.10),rough=0.4,sss=0.5)
    whole=ellipsoid('fruit',1.0,1.0,'X'); whole.scale=(1.05,1,0.92)
    elong=1.0
else:
    skin=grape_mat(); fl=flesh_mat() if not os.environ.get('DBG') else mat('red',(1,0,0))
    whole=ellipsoid('fruit',1.0,1.25,'X')
whole.data.materials.append(skin); whole.data.materials.append(fl)
ZC=-1.0+ (0.92 if TOMATO else 1.0)
whole.location=(0,0,ZC)
hp=cut_mesh(whole,(0,0,0),(0,1,0),True,name='hp')   # y>0
hn=cut_mesh(whole,(0,0,0),(0,1,0),False,name='hn')  # y<0
qs={}
for nm,src in (('hp',hp),('hn',hn)):
    a=cut_mesh(src,(0,0,0),(0,0,1),True,name=nm+'_zp'); bq=cut_mesh(src,(0,0,0),(0,0,1),False,name=nm+'_zn')
    qs[nm]=(a,bq)
for o in [hp,hn]+[x for v in qs.values() for x in v]:
    pass
    o.scale=whole.scale
    for p in o.data.polygons:
        if p.material_index==0: p.use_smooth=True
if TOMATO:
    # calyx
    bpy.ops.mesh.primitive_cone_add(vertices=5,radius1=0.55,radius2=0.0,depth=0.08,location=(0,0,ZC+0.9)); cal=bpy.context.object
    cal.data.materials.append(mat('cal',(0.08,0.35,0.05),rough=0.6))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.06,depth=0.3,location=(0,0,ZC+1.02)); st=bpy.context.object
    st.data.materials.append(mat('st',(0.12,0.4,0.07),rough=0.6))
# knife
me=bpy.data.meshes.new('blade'); bm=bmesh.new()
L0,L1=-1.7,1.9; H=1.1
prof=[(-0.035,H),(0.035,H),(0.0,0.0)]
vs=[]
for x in (L0,L1):
    for (y,z) in prof:
        zz=z if x==L0 else (z if z==0 else z*0.35)
        vs.append(bm.verts.new((x,y,zz)))
bm.faces.new([vs[0],vs[1],vs[2]]); bm.faces.new([vs[5],vs[4],vs[3]])
for a,b2 in ((0,1),(1,2),(2,0)):
    bm.faces.new([vs[a],vs[b2],vs[b2+3],vs[a+3]])
bm.normal_update(); bm.to_mesh(me); bm.free()
blade=bpy.data.objects.new('blade',me); bpy.context.collection.objects.link(blade)
blade.data.materials.append(mat('steel',(0.82,0.84,0.86),rough=0.18,metal=1.0))
bpy.ops.mesh.primitive_cube_add(size=1,location=(L0-0.75,0,H*0.6)); handle=bpy.context.object
handle.scale=(1.5,0.22,0.36); hb=handle.modifiers.new('b','BEVEL'); hb.width=0.08; hb.segments=5
handle.data.materials.append(mat('handle',(0.06,0.18,0.25),rough=0.4))
handle.parent=blade; handle.location=(L0-0.75,0,H*0.6)
for o in (blade,handle): pass
for p in me.polygons: p.use_smooth=False

# lights + camera
area_light((5,-5,7),1500,6)
area_light((-6,-2,4),500,5,color=(0.85,0.92,1))
area_light((0,6,5),700,4)
cam=camera((5.2,-8.0,6.4),(0,0,-0.4),lens=50)
cam.data.dof.use_dof=False

def set_vis(o,v):
    o.hide_render=not v

RX=lambda a: Euler((a,0,0))
def frame(f):
    t=f/FPS
    if TOMATO:
        kn=[(0.25,0.85,0.0)]; swap=0.85; sep=(0.9,1.6); q=None
    else:
        kn=[(0.35,0.95,0.0),(10.2,10.62,1.15),(10.66,11.08,-1.15)]; swap=0.95; sep=(1.0,2.0); q=(10.62,11.08)
    # knife position
    kz=3.2; ky=0; vis=False
    for (a,bb,yy) in kn:
        if a-0.35<=t<=bb+0.5:
            vis=True; ky=yy
            if t<a: kz=3.2
            elif t<=bb: kz=3.2-(3.2-(-1.0))*ease(  (t-a)/(bb-a) )
            else: kz=-1.0+(3.2+1.0)*ease((t-bb)/0.45)
    set_vis(blade,vis); set_vis(handle,vis)
    blade.location=(0,ky,kz)
    whole_v = t<swap
    set_vis(whole,whole_v)
    if TOMATO:
        for o in (cal,st): set_vis(o,whole_v)
    s=ease((t-sep[0])/(sep[1]-sep[0])) if t>=swap else 0
    yoff=1.15*s
    ang=math.radians(90)*s
    zc=ZC
    # halves: rotate so caps face up
    for nm,sign,half in (('hp',1,hp),('hn',-1,hn)):
        rot=RX(-ang if sign>0 else ang)
        half.rotation_euler=rot; half.location=(0,sign*yoff,zc)
        set_vis(half, t>=swap)
        if q:
            a,bq=qs[nm]
            qa,qb=(q[0],q[0]+0.45) if sign>0 else (q[1]-0.02,q[1]+0.43)
            qon = t>=qa+0.0 and t>=((10.2+10.62)/2 if sign>0 else (10.66+11.08)/2)
            sp=ease((t-qa)/0.6)*0.22
            if qon:
                set_vis(half,False)
                for piece,d in ((a,1),(bq,-1)):
                    piece.rotation_euler=rot
                    # orig +z maps to world +y*sign(for hp) ; spread along world y
                    dy = d*sp* (1 if sign>0 else -1)
                    piece.location=(0,sign*yoff+dy,zc); set_vis(piece,True)
            else:
                for piece in (a,bq): set_vis(piece,False)
    # camera gentle move
    if TOMATO:
        cam.location=Vector((5.2,-8.0,6.4))*(1-0.08*ease(t/DUR))
    else:
        ang2=math.radians(-8+16*ease(t/DUR))
        base=Vector((5.2,-8.0,6.4)); r=math.hypot(base.x,base.y); th=math.atan2(base.y,base.x)+ang2
        k=1-0.12*ease(min(1,t/2.2))
        cam.location=Vector((r*math.cos(th)*k, r*math.sin(th)*k, 6.4*k))
        d=Vector((0,0,-0.5))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    if not q:
        for v in qs.values():
            for p in v: set_vis(p,False)

fl_=FRAMES if FRAMES is not None else range(N)
import time
for f in fl_:
    frame(f); sc.render.filepath=f'{OUT}/{f:04d}.png'
    t0=time.time(); bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t0,1),flush=True)
if os.environ.get('DBG'):
    frame(90); bpy.context.view_layer.update()
    for o in (hp,hn):
        caps=[p for p in o.data.polygons if p.material_index==1]
        print(o.name,'hidden',o.hide_render,'ncap',len(caps),'normal_world',[ (o.matrix_world.to_3x3()@p.normal) for p in caps][:1], 'mats',[m.name for m in o.data.materials])
