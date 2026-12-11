import sys, os, math, bpy, bmesh, time, random
sys.path.insert(0,'/home/user/heb/grape3d')
from lib import *
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
OUT=args[0]; FRAMES=[int(x) for x in args[1].split(',')] if args[1]!='all' else None
RES=int(args[2]); SAMP=int(args[3])
os.makedirs(OUT,exist_ok=True)
sc=reset(RES,SAMP); sc.render.resolution_y=int(RES*1.25)
DUR=5.6; N=int(DUR*FPS)
ZT,ZB=4.2,-4.6
def R(z):  # inner radius profile: wide throat -> narrow airway
    u=(z-ZB)/(ZT-ZB)
    return 0.82+0.75*ease(max(0,min(1,(u-0.45)/0.55)))
# lathe mesh (closed wall with thickness)
me=bpy.data.meshes.new('tube'); bm=bmesh.new()
NZ=80; NA=96; TH=0.22
rows_in=[];rows_out=[]
for i in range(NZ+1):
    z=ZB+(ZT-ZB)*i/NZ; r=R(z)
    rows_in.append([bm.verts.new((r*math.cos(2*math.pi*a/NA), r*math.sin(2*math.pi*a/NA), z)) for a in range(NA)])
    rows_out.append([bm.verts.new(((r+TH)*math.cos(2*math.pi*a/NA), (r+TH)*math.sin(2*math.pi*a/NA), z)) for a in range(NA)])
for i in range(NZ):
    for a in range(NA):
        b=(a+1)%NA
        bm.faces.new([rows_in[i][a],rows_in[i+1][a],rows_in[i+1][b],rows_in[i][b]])
        bm.faces.new([rows_out[i][a],rows_out[i][b],rows_out[i+1][b],rows_out[i+1][a]])
for rows,(ri,ro) in ((0,(rows_in[0],rows_out[0])),(1,(rows_in[-1],rows_out[-1]))):
    for a in range(NA):
        b=(a+1)%NA; bm.faces.new([ri[a],ri[b],ro[b],ro[a]] if rows==1 else [ri[a],ro[a],ro[b],ri[b]])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bm.to_mesh(me); bm.free()
tube=bpy.data.objects.new('tube',me); bpy.context.collection.objects.link(tube)
for p in me.polygons: p.use_smooth=True
wall=mat('wall',(0.86,0.45,0.42),rough=0.35,sss=0.4,coat=0.4)
wall.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1.0,0.35,0.3)
cutf=mat('cutface',(0.95,0.62,0.58),rough=0.6)
tube.data.materials.append(wall); tube.data.materials.append(cutf)
half=cut_mesh(tube,(0,0,0),(0,1,0),True,name='tube_half')
bpy.data.objects.remove(tube,do_unlink=True)
# cartilage rings in the narrow part
ringm=mat('ring',(0.97,0.86,0.82),rough=0.45,sss=0.3)
z=ZB+0.4
while z<ZB+(ZT-ZB)*0.5:
    bpy.ops.mesh.primitive_torus_add(major_radius=R(z)+0.02,minor_radius=0.075,major_segments=96,minor_segments=16,location=(0,0,z))
    tr=bpy.context.object; tr.data.materials.append(ringm); tr.data.materials.append(ringm)
    h=cut_mesh(tr,(0,0,0),(0,1,0),True,name='ring_h'); h.location=(0,0,z)
    bpy.data.objects.remove(tr,do_unlink=True)
    for p in h.data.polygons: p.use_smooth=True
    z+=0.62
# grape
skin=grape_mat(); fl=flesh_mat()
g=ellipsoid('grape',0.9,1.18,'Z'); g.data.materials.append(skin)
# find lodge z: where R(z)=0.9*0.98
zl=ZT
zz=ZT
while zz>ZB:
    if R(zz)<=0.9*0.99: zl=zz+0.9*0.35; break
    zz-=0.01
ZLODGE=zl
# air particles
airm=mat('air',(0.25,0.6,1.0),emit=((0.2,0.55,1.0),2.2))
redm=mat('airred',(1.0,0.12,0.1),emit=((1.0,0.08,0.05),2.6))
random.seed(7)
P=[]
for i in range(46):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075,segments=16,ring_count=8); o=bpy.context.object
    o.data.materials.append(airm)
    P.append(dict(o=o,ph=random.random(),ang=random.random()*2*math.pi,rr=random.random()**0.5*0.55,sp=random.uniform(2.4,3.0)))
area_light((3,-6,5),1500,6)
area_light((-4,-5,-2),700,6,color=(0.9,0.95,1))
area_light((0,-3,8),500,3)
cam=camera((3.2,-12.5,2.2),(0,0,-0.1),lens=46)
T_IN0,T_IN1=0.55,2.0
L=ZT-ZB+1.0
def gz(t):
    if t<T_IN0: return ZT+3
    u=(t-T_IN0)/(T_IN1-T_IN0)
    if u<1: return ZT+2.5-(ZT+2.5-ZLODGE)*(u**1.6)
    k=t-T_IN1; return ZLODGE-0.08*math.exp(-6*k)*math.cos(18*k)
def frame(f):
    t=f/FPS
    z=gz(t); g.location=(0,0,z)
    sq=1.0
    if t>T_IN1: k=t-T_IN1; sq=1-0.06*math.exp(-5*k)*math.cos(16*k)
    g.scale=(1/ math.sqrt(sq),1/math.sqrt(sq),sq)
    g.rotation_euler=(0.2*(1-min(1,max(0,(t-T_IN0)/1.4))),0,0.5*t)
    blocked=t>=T_IN1
    for p in P:
        # position along path, starting from top (ZT+0.5) moving down
        dist=(t*p['sp']+p['ph']*L)
        cycle=int(dist//L); zp=ZT+0.5-(dist%L)
        # spawn time of this cycle
        spawn_t=(cycle*L-p['ph']*L)/p['sp']
        o=p['o']; x=p['rr']*R(max(ZB,min(ZT,zp)))*math.cos(p['ang']); y=p['rr']*R(max(ZB,min(ZT,zp)))*math.sin(p['ang'])
        vis=True; red=False
        if blocked:
            topg=ZLODGE+0.9*1.18
            # particles spawned after block, or that were above the grape at block time, pile up above grape
            d_at_block=(T_IN1*p['sp']+p['ph']*L); cyc_b=int(d_at_block//L); z_at_block=ZT+0.5-(d_at_block%L)
            if cycle>cyc_b or z_at_block>topg:
                # stop at grape top, stacked
                stop=topg+0.12+p['ph']*1.6
                zp=max(zp,stop) if cycle==cyc_b else stop
                red= t>T_IN1+0.35
            elif z_at_block<ZLODGE-0.9*1.18:
                pass  # below, keep falling, no respawn
                if cycle>cyc_b: vis=False
            else:
                vis=False
        o.location=(x,y,zp)
        o.hide_render=not vis or zp<ZB-0.3 or zp>ZT+0.6
        o.active_material = redm if red else airm
fl=FRAMES if FRAMES is not None else range(N)
for f in fl:
    frame(f); sc.render.filepath=f'{OUT}/{f:04d}.png'
    t0=time.time(); bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t0,1),flush=True)
