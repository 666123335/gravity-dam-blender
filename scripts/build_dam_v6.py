# -*- coding: utf-8 -*-
# v6 增强：双层噪声混凝土、锥形针叶树、细分地形、反射水面，Cycles渲染
# 用法：在 Blender 5.3 中以 --python 运行；脚本位于项目 scripts/ 目录下
import bpy, os, math, random

# 项目根 = 脚本上一级目录（gravity_dam/）
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(BASE, "shots_v6")
RENDERS = os.path.join(BASE, "renders")
MODELS = os.path.join(BASE, "models")
for d in (SHOTS, RENDERS, MODELS):
    os.makedirs(d, exist_ok=True)

def get_v3d():
    win = bpy.context.window_manager.windows[0]
    for area in win.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces[0]
            region = next(r for r in area.regions if r.type == 'WINDOW')
            return win, area, space, region

def view_camera():
    win, area, space, region = get_v3d()
    space.camera = bpy.context.scene.camera
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.view3d.view_axis(type='FRONT')
        bpy.ops.view3d.view_camera()

def set_front_ortho():
    win, area, space, region = get_v3d()
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.view3d.view_axis(type='FRONT')
        bpy.ops.view3d.view_all()
    space.region_3d.view_perspective = 'ORTHO'

def set_shading(mode='SOLID', mat_color=False):
    _, _, space, _ = get_v3d()
    space.shading.type = mode
    if mat_color: space.shading.color_type = 'MATERIAL'

def shot(name):
    bpy.ops.screen.screenshot(filepath=os.path.join(SHOTS, name))
    print("SHOT:", name)

def use_cam(name):
    bpy.context.scene.camera = bpy.data.objects[name]
    view_camera()

def new_collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col

def make_mesh(name, verts, faces, col=None):
    me = bpy.data.meshes.new(name + "_Mesh"); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me)
    (col or bpy.context.collection).objects.link(ob)
    return ob

def box(col, name, x0, x1, y0, y1, z0, z1):
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
         (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(4,0,3,7)]
    return make_mesh(name, v, f, col)

def plane(col, name, x0, x1, y0, y1, z):
    return make_mesh(name, [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [(0,1,2,3)], col)

def cyl(col, name, cx, cy, z0, z1, r=0.12, seg=10):
    verts=[]
    for z in (z0,z1):
        for k in range(seg):
            a=2*math.pi*k/seg
            verts.append((cx+r*math.cos(a), cy+r*math.sin(a), z))
    f=[(k,(k+1)%seg,seg+(k+1)%seg,seg+k) for k in range(seg)]
    f.append(tuple(range(seg-1,-1,-1))); f.append(tuple(range(seg,2*seg)))
    return make_mesh(name, verts, f, col)

def cone(col, name, cx, cy, z0, z1, r, seg=9):
    verts=[]
    for k in range(seg):
        a=2*math.pi*k/seg
        verts.append((cx+r*math.cos(a), cy+r*math.sin(a), z0))
    verts.append((cx, cy, z1))
    apex=seg
    f=[(k,(k+1)%seg,apex) for k in range(seg)]
    f.append(tuple(range(seg-1,-1,-1)))
    return make_mesh(name, verts, f, col)

def pine(col, name, cx, cy, z, s):
    # 三段下宽上窄圆锥叠成针叶松树，树干在底部
    cyl(col, name+"_tr", cx, cy, z, z+2.2*s, 0.16*s)
    cone(col, name+"_c1", cx, cy, z+1.4*s, z+3.2*s, 1.7*s)
    cone(col, name+"_c2", cx, cy, z+2.6*s, z+4.4*s, 1.25*s)
    cone(col, name+"_c3", cx, cy, z+3.8*s, z+5.4*s, 0.8*s)

def make_camera(name, eye, target, focal=35):
    sc = bpy.context.scene
    tgt = bpy.data.objects.new(name+"_T", None); sc.collection.objects.link(tgt); tgt.location=target
    cd = bpy.data.cameras.new(name); cd.lens=focal
    cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam); cam.location=eye
    con = cam.constraints.new('TRACK_TO'); con.target=tgt
    con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
    return cam

# ---------- 程序化地形 ----------
def fbm(x, y):
    v=0.0; amp=1.0; f=0.025
    for _ in range(4):
        v += amp*math.sin(x*f+1.3)*math.cos(y*f*1.1+0.7)
        amp*=0.5; f*=2.1
    return v

def terrain_z(x, y):
    ay=abs(y)
    rise=min(max(0.0,(ay-55)/50.0)*45.0, 55.0)
    return -2.0 + rise + fbm(x,y)*4.0

def build_terrain(col):
    xmin,xmax,ymin,ymax,step=-125,125,-110,110,3.0
    nx=int((xmax-xmin)/step)+1; ny=int((ymax-ymin)/step)+1
    verts=[]; faces=[]
    for j in range(ny):
        y=ymin+j*step
        for i in range(nx):
            x=xmin+i*step
            verts.append((x,y,terrain_z(x,y)))
    for j in range(ny-1):
        for i in range(nx-1):
            a=j*nx+i; faces.append((a,a+1,a+nx+1,a+nx))
    return make_mesh("SM_Terrain", verts, faces, col)

# ---------- 材质 ----------
def noise_mat(name, c0, c1, scale, detail, bump, rough, metallic=0.0, alpha=1.0, transmission=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; nodes=nt.nodes; links=nt.links
    bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    noise=nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=detail; noise.inputs['Roughness'].default_value=0.7
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(*c0,1.0); ramp.color_ramp.elements[1].color=(*c1,1.0)
    links.new(noise.outputs[0],ramp.inputs['Fac']); links.new(ramp.outputs['Color'],bsdf.inputs['Base Color'])
    bmp=nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value=bump
    links.new(noise.outputs[0],bmp.inputs['Height']); links.new(bmp.outputs['Normal'],bsdf.inputs['Normal'])
    bsdf.inputs['Roughness'].default_value=rough; bsdf.inputs['Metallic'].default_value=metallic
    if 'Transmission Weight' in bsdf.inputs: bsdf.inputs['Transmission Weight'].default_value=transmission
    m.diffuse_color=(*c1,alpha)
    if alpha<1.0:
        bsdf.inputs['Alpha'].default_value=alpha
        try: m.surface_render_method='BLENDED'
        except Exception: pass
    return m

def concrete_mat():
    # 借鉴开源程序化PBR做法：噪声1控颜色斑驳，噪声2控粗糙度变化，叠加bump
    m=bpy.data.materials.new("MAT_Concrete"); m.use_nodes=True
    nt=m.node_tree; nodes=nt.nodes; links=nt.links
    bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    n1=nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=6.0
    n1.inputs['Detail'].default_value=4.0; n1.inputs['Roughness'].default_value=0.7
    r1=nodes.new('ShaderNodeValToRGB')
    r1.color_ramp.elements[0].color=(0.30,0.29,0.28,1.0)
    r1.color_ramp.elements[1].color=(0.74,0.73,0.69,1.0)
    links.new(n1.outputs[0],r1.inputs['Fac'])
    links.new(r1.outputs['Color'],bsdf.inputs['Base Color'])
    n2=nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=25.0
    n2.inputs['Detail'].default_value=2.0
    r2=nodes.new('ShaderNodeValToRGB')
    r2.color_ramp.elements[0].color=(0.82,0.82,0.82,1.0)
    r2.color_ramp.elements[1].color=(0.96,0.96,0.96,1.0)
    links.new(n2.outputs[0],r2.inputs['Fac'])
    links.new(r2.outputs['Color'],bsdf.inputs['Roughness'])
    bmp=nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value=0.5
    links.new(n1.outputs[0],bmp.inputs['Height'])
    links.new(bmp.outputs['Normal'],bsdf.inputs['Normal'])
    m.diffuse_color=(0.6,0.59,0.56,1.0)
    return m

def simple_mat(name, color, rough, metallic=0.0, alpha=1.0, emission=None, estr=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bsdf=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value=(*color,1.0)
    bsdf.inputs['Roughness'].default_value=rough; bsdf.inputs['Metallic'].default_value=metallic
    if emission:
        bsdf.inputs['Emission Color'].default_value=(*emission,1.0); bsdf.inputs['Emission Strength'].default_value=estr
    m.diffuse_color=(*color,alpha)
    if alpha<1.0:
        bsdf.inputs['Alpha'].default_value=alpha
        try: m.surface_render_method='BLENDED'
        except Exception: pass
    return m

def assign(name, mat):
    ob=bpy.data.objects.get(name)
    if ob is None: return
    if ob.data.materials: ob.data.materials[0]=mat
    else: ob.data.materials.append(mat)

def assign_prefix(prefix, mat):
    for o in bpy.data.objects:
        if prefix in o.name: assign(o.name, mat)

# ---------- 参数 ----------
H, TOP_W, BOT_W, HALF_L = 60.0, 6.0, 51.0, 60.0
queue=[]

def s01_cleanup():
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    sc=bpy.context.scene; sc.unit_settings.system='METRIC'; sc.unit_settings.length_unit='METERS'
    make_camera("CamValley",(98,0,14),(-10,0,28),32)
    make_camera("CamScene",(0,-135,95),(0,0,12),35)
    make_camera("CamCrown",(120,-120,105),(-5,0,15),38)
    make_camera("CamFinal",(70,-155,128),(0,0,8),26)
    make_camera("CamClose",(62,-58,52),(26,0,28),35)
    set_front_ortho(); shot("01_cleanup.png")

def s02_dam():
    col=new_collection("COL_Dam")
    y0,y1=-HALF_L,HALF_L
    v=[(0,y0,0),(BOT_W,y0,0),(TOP_W,y0,H),(0,y0,H),
       (0,y1,0),(BOT_W,y1,0),(TOP_W,y1,H),(0,y1,H)]
    f=[(0,1,5,4),(0,4,7,3),(3,2,6,7),(1,2,6,5),(0,3,2,1),(4,5,6,7)]
    dam=make_mesh("SM_DamBody",v,f,col)
    bev=dam.modifiers.new("EdgeBevel",'BEVEL'); bev.width=1.2; bev.segments=2
    for yc in (-10,0,10):
        box(col,f"SM_Pier_{yc}",1.0,4.2,yc-1.8,yc+1.8,H,68.0)
    for ya,yb in ((-8,-2),(2,8)):
        box(col,f"SM_Gate_{ya}",3.8,4.3,ya,yb,H,66.0)
        plane(col,f"SM_Weir_{ya}",4.0,28.5,ya,yb,63.5)
    box(col,"SM_CrownRoad",0,TOP_W,-HALF_L,HALF_L,H,H+0.8)
    box(col,"SM_Wall",0,1.6,-HALF_L,HALF_L,H,H+3.2)
    colr=new_collection("COL_Rail")
    for sx in (0.6,5.4):
        for yv in range(-54,55,6):
            box(colr,f"SM_Post_{sx}_{yv}",sx-0.15,sx+0.15,yv-0.15,yv+0.15,H+0.8,H+2.0)
        for zr in (H+1.3,H+1.9):
            box(colr,f"SM_Rail_{sx}_{zr}",sx-0.12,sx+0.12,-54,54,zr,zr+0.12)
    colt=new_collection("COL_Basin")
    box(colt,"SM_Basin",51,64,-30,30,-3,0)
    box(colt,"SM_Appron",64,80,-38,38,-3,0)
    use_cam("CamScene"); shot("02_dam.png")

def s03_terrain():
    col=new_collection("COL_Terrain")
    build_terrain(col)
    use_cam("CamScene"); shot("03_terrain.png")

def s04_water():
    colw=new_collection("COL_Water")
    plane(colw,"SM_Reservoir",-115,0,-75,75,45)
    plane(colw,"SM_Downstream",51,115,-32,32,2)
    use_cam("CamScene"); shot("04_water.png")

def s05_trees():
    colt=new_collection("COL_Trees")
    random.seed(7)
    n=0
    for _ in range(130):
        y=random.choice([-1,1])*random.uniform(68,140)
        x=random.uniform(-115,115)
        if -12 < x < 88: continue
        z=terrain_z(x,y)
        if z < 3: continue
        s=random.uniform(0.9,2.0)
        pine(colt, f"TR_{n}", x, y, z, s)
        n+=1
    use_cam("CamScene"); shot("05_trees.png")

def s06_materials():
    mc=concrete_mat()
    mtr=noise_mat("MAT_Terrain",(0.18,0.19,0.10),(0.42,0.46,0.26),2.5,3.0,0.5,0.95)
    mw=noise_mat("MAT_Water",(0.06,0.22,0.50),(0.16,0.42,0.68),3.0,2.0,0.15,0.02,alpha=0.88,transmission=0.15)
    mg=simple_mat("MAT_Green",(0.10,0.30,0.09),0.9)
    mt=simple_mat("MAT_Trunk",(0.24,0.15,0.09),0.9)
    mm=simple_mat("MAT_Metal",(0.5,0.52,0.55),0.35,metallic=0.8)
    ma=simple_mat("MAT_Asphalt",(0.16,0.16,0.16),0.9)
    assign("SM_DamBody",mc); assign_prefix("SM_Pier_",mc); assign("SM_Wall",mc)
    assign_prefix("SM_Weir_",mc); assign("SM_Basin",mc); assign("SM_Appron",mtr)
    assign("SM_Terrain",mtr)
    assign("SM_Reservoir",mw); assign("SM_Downstream",mw)
    assign_prefix("_c",mg); assign_prefix("_tr",mt)
    assign_prefix("SM_Post_",mm); assign_prefix("SM_Rail_",mm)
    assign("SM_CrownRoad",ma)
    set_shading('SOLID',mat_color=True); use_cam("CamScene"); shot("06_materials.png")

def s07_lights():
    set_shading('SOLID')
    sc=bpy.context.scene
    sk=bpy.data.lights.new("LGT_Key",type='SUN'); sk.energy=3.5; sk.color=(1.0,0.96,0.86)
    try: sk.angle=math.radians(8)
    except Exception: pass
    key=bpy.data.objects.new("LGT_Key",sk); sc.collection.objects.link(key)
    key.rotation_euler=(math.radians(50),0,math.radians(35))
    fl=bpy.data.lights.new("LGT_Fill",type='AREA'); fl.energy=300; fl.color=(0.82,0.88,1.0)
    fill=bpy.data.objects.new("LGT_Fill",fl); sc.collection.objects.link(fill); fill.location=(-40,-60,90)
    sc.world.use_nodes=True
    wtn=sc.world.node_tree.nodes; wtl=sc.world.node_tree.links
    bg=next(n for n in wtn if n.type=='BACKGROUND')
    sky=wtn.new('ShaderNodeTexSky'); sky.sky_type='HOSEK_WILKIE'
    try: sky.sun_elevation=math.radians(38); sky.sun_rotation=math.radians(40)
    except Exception: pass
    wtl.new(sky.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.2
    use_cam("CamScene"); shot("07_lights.png")

def s08_render():
    sc=bpy.context.scene; sc.render.engine='CYCLES'
    cp=bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX','CUDA'):
        try:
            cp.compute_device_type=dt; cp.get_devices()
            if any(d.type==dt for d in cp.devices):
                for d in cp.devices: d.use=(d.type==dt)
                sc.cycles.device='GPU'; print("GPU",dt); break
        except Exception as e: print("dev fail",dt,repr(e)[:50])
    sc.cycles.samples=512; sc.cycles.use_denoising=True
    sc.cycles.max_bounces=12; sc.cycles.diffuse_bounces=8; sc.cycles.glossy_bounces=4
    sc.render.resolution_x=1920; sc.render.resolution_y=1080
    try:
        sc.view_settings.view_transform='AgX'
        sc.view_settings.look='AgX - Medium High Contrast'
        sc.view_settings.exposure=0.3
    except Exception: pass
    def render_to(cam, name):
        use_cam(cam)
        sc.render.filepath=os.path.join(RENDERS,name)
        bpy.ops.render.render(write_still=True)
    render_to("CamFinal","gravity_dam_v6_final.png")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODELS,"gravity_dam_v6.blend"))
    print("RENDER_DONE")

for fn,g in [(s01_cleanup,2.0),(s02_dam,2.0),(s03_terrain,2.0),(s04_water,2.0),
             (s05_trees,2.0),(s06_materials,3.0),(s07_lights,2.0),(s08_render,1.0)]:
    queue.append((fn,g))

idx=[0]
def runner():
    if idx[0]>=len(queue):
        bpy.ops.wm.quit_blender(); return None
    fn,g=queue[idx[0]]
    try: fn()
    except Exception as e: print("STAGE_ERROR",idx[0],repr(e)[:160])
    idx[0]+=1; return g
bpy.app.timers.register(runner, first_interval=3.0)
