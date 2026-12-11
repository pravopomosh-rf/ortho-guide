import bpy, bmesh, math, random
from mathutils import Vector
FPS=30
def reset(res=960, samples=20):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=samples
    sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=8
    sc.render.resolution_x=res; sc.render.resolution_y=res
    sc.render.film_transparent=True
    sc.render.fps=FPS
    sc.view_settings.view_transform='AgX'
    try: sc.view_settings.look='AgX - Punchy'
    except Exception: pass
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.85,0.93,0.97,1); bg.inputs[1].default_value=0.6
    return sc

def mat(name, color, rough=0.35, sss=0.0, coat=0.0, metal=0.0, emit=None, alpha=1.0, transm=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if sss:
        b.inputs['Subsurface Weight'].default_value=sss
        b.inputs['Subsurface Radius'].default_value=(0.4,0.9,0.25)
        b.inputs['Subsurface Scale'].default_value=0.15
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=0.08
    if transm: b.inputs['Transmission Weight'].default_value=transm
    if emit:
        b.inputs['Emission Color'].default_value=(*emit[0],1); b.inputs['Emission Strength'].default_value=emit[1]
    if alpha<1: b.inputs['Alpha'].default_value=alpha
    return m

def grape_mat(base=(0.16,0.42,0.03)):
    m=mat('grape',base,rough=0.28,sss=0.35,coat=0.7)
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    noise=nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=3; noise.inputs['Detail'].default_value=2
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(base[0]*0.75,base[1]*0.8,base[2]*0.7,1)
    ramp.color_ramp.elements[1].color=(base[0]*1.35,base[1]*1.15,base[2]*1.3,1)
    nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'],b.inputs['Base Color'])
    return m

def flesh_mat():
    m=mat('flesh',(0.66,0.84,0.30),rough=0.25,sss=0.2,coat=0.6)
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); g=nt.nodes.new('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(0.8,1,1)
    rp=nt.nodes.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].color=(0.30,0.58,0.05,1); rp.color_ramp.elements[1].color=(0.66,0.84,0.30,1)
    rp.color_ramp.elements[0].position=0.02; rp.color_ramp.elements[1].position=0.35
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],g.inputs['Vector'])
    nt.links.new(g.outputs['Fac'],rp.inputs['Fac']); nt.links.new(rp.outputs['Color'],b.inputs['Base Color'])
    return m

def ellipsoid(name, r=1.0, elong=1.25, axis='Z', seg=96, rings=48):
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=5,radius=r)
    s={'Z':(1,1,elong),'X':(elong,1,1),'Y':(1,elong,1)}[axis]
    bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=True
    return ob

def cut_mesh(src_ob, plane_co, plane_no, keep_positive=True, cap_mat_index=1, name=None):
    """boolean-cut copy of src mesh by plane; cap gets material slot cap_mat_index"""
    me=src_ob.data.copy()
    ob=bpy.data.objects.new(name or src_ob.name+'_cut',me); bpy.context.collection.objects.link(ob)
    # cutter cube on the removed side
    n=Vector(plane_no).normalized(); c=Vector(plane_co)
    bpy.ops.mesh.primitive_cube_add(size=10); cut=bpy.context.object
    side=-1 if keep_positive else 1
    cut.location=c+n*side*5.0
    cut.rotation_euler=n.to_track_quat('Z','Y').to_euler()
    cut.data.materials.clear()
    for i in range(len(me.materials)): cut.data.materials.append(me.materials[i] if i!=cap_mat_index else me.materials[i])
    for p in cut.data.polygons: p.material_index=cap_mat_index
    mod=ob.modifiers.new('bool','BOOLEAN'); mod.operation='DIFFERENCE'; mod.object=cut; mod.solver='EXACT'
    try: mod.material_mode='TRANSFER'
    except Exception: pass
    dg=bpy.context.evaluated_depsgraph_get()
    nm=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); ob.data=nm
    bpy.data.objects.remove(cut,do_unlink=True)
    for p in nm.polygons:
        if p.material_index==cap_mat_index: p.use_smooth=False
    return ob

def area_light(loc, energy, size, rot=None, color=(1,1,1)):
    bpy.ops.object.light_add(type='AREA',location=loc); L=bpy.context.object
    L.data.energy=energy; L.data.size=size; L.data.color=color
    d=Vector((0,0,0))-Vector(loc); L.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    return L

def camera(loc, target=(0,0,0), lens=60):
    bpy.ops.object.camera_add(location=loc); c=bpy.context.object
    d=Vector(target)-Vector(loc); c.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    c.data.lens=lens; bpy.context.scene.camera=c
    return c

def shadow_catcher(z, size=40):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z)); p=bpy.context.object
    p.is_shadow_catcher=True
    return p

def ease(t):  # smoothstep-ish easeInOutCubic
    t=max(0,min(1,t)); return 4*t*t*t if t<0.5 else 1-((-2*t+2)**3)/2
def ease_out(t):
    t=max(0,min(1,t)); return 1-(1-t)**3
def back_out(t,s=1.7):
    t=max(0,min(1,t)); t-=1; return t*t*((s+1)*t+s)+1
def key(ob, f, loc=None, rot=None, scale=None):
    if loc is not None: ob.location=loc; ob.keyframe_insert('location',frame=f)
    if rot is not None: ob.rotation_euler=rot; ob.keyframe_insert('rotation_euler',frame=f)
    if scale is not None: ob.scale=scale; ob.keyframe_insert('scale',frame=f)
