# -*- coding: utf-8 -*-
# v7.1 写实工程风：高空俯瞰机位、提亮混凝土与天光、环抱地形、反射水面、可见针叶树冠
import bpy, os, math, random

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(BASE, "assets")
SHOTS = os.path.join(BASE, "shots")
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

def set_shading(mode='SOLID', mat_color=False):
    _, _, space, _ = get_v3d()
    space.shading.type = mode
    if mat_color: space.shading.color_type = 'MATERIAL'

def shot(name):
    bpy.ops.screen.screenshot(filepath=os.path.join(SHOTS, name))
    print("SHOT:", name)

def use_cam(name):
    bpy.context.scene.camera = bpy.data.objects[name]
    win, area, space, region = get_v3d()
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.view3d.view_camera()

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

def cone(col, name, cx, cy, z0, z1, r, seg=10):
    verts=[]
    for k in range(seg):
        a=2*math.pi*k
        verts.append((cx+r*math.cos(a), cy+r*math.sin(a), z0))
    verts.append((cx, cy, z1)); apex=seg
    f=[(k,(k+1)%seg,apex) for k in range(seg)]
    f.append(tuple(range(seg-1,-1,-1)))
    return make_mesh(name, verts, f, col)

def make_camera(name, eye, target, focal=30):
    sc = bpy.context.scene
    tgt = bpy.data.objects.new(name+"_T", None); sc.collection.objects.link(tgt); tgt.location=target
    cd = bpy.data.cameras.new(name); cd.lens=focal
    cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam); cam.location=eye
    con = cam.constraints.new('TRACK_TO'); con.target=tgt
    con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
    return cam

# ---------- 环抱河谷地形 ----------
def fbm(x, y):
    v=0.0; amp=1.0; f=0.018
    for _ in range(5):
        v += amp*math.sin(x*f+1.3)*math.cos(y*f*1.1+0.7)
        amp*=0.5; f*=2.05
    return v

def terrain_z(x, y):
    ay = abs(y)
    if ay <= 30:
        base = -1.5 + (ay/30.0)*3.0          # 中部河槽
    elif ay <= 62:
        base = 1.5 + (ay-30.0)/(62.0-30.0)*60.0   # 坝肩抬升到约61
    else:
        base = 61.0 + min((ay-62.0)/35.0*28.0, 30.0)  # 向外山体
    # 坝体下方压平到基岩 -1.5
    if abs(y) <= 60 and -3 <= x <= 58:
        rock=-1.5
        d=min(abs(abs(y)-60), abs(x+3), abs(x-58))
        w=max(0.0,min(1.0,d/7.0))
        base=rock*(1-w)+base*w
    return base + fbm(x,y)*4.0

def build_terrain(col):
    xmin,xmax,ymin,ymax,step=-140,140,-130,130,2.5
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

def bsdf_of(m):
    return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

def concrete_mat():
    m=bpy.data.materials.new("MAT_Concrete"); m.use_nodes=True
    nt=m.node_tree; nodes=nt.nodes; links=nt.links; bsdf=bsdf_of(m)
    n1=nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=4.5
    n1.inputs['Detail'].default_value=5.0; n1.inputs['Roughness'].default_value=0.75
    r1=nodes.new('ShaderNodeValToRGB')
    r1.color_ramp.elements[0].color=(0.38,0.37,0.36,1.0)
    r1.color_ramp.elements[1].color=(0.80,0.79,0.75,1.0)
    links.new(n1.outputs[0],r1.inputs['Fac']); links.new(r1.outputs['Color'],bsdf.inputs['Base Color'])
    n2=nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=20.0
    n2.inputs['Detail'].default_value=2.0
    r2=nodes.new('ShaderNodeValToRGB')
    r2.color_ramp.elements[0].color=(0.78,0.78,0.78,1.0)
    r2.color_ramp.elements[1].color=(0.95,0.95,0.95,1.0)
    links.new(n2.outputs[0],r2.inputs['Fac']); links.new(r2.outputs['Color'],bsdf.inputs['Roughness'])
    bmp=nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value=0.5
    links.new(n1.outputs[0],bmp.inputs['Height']); links.new(bmp.outputs['Normal'],bsdf.inputs['Normal'])
    bsdf.inputs['Roughness'].default_value=0.85
    m.diffuse_color=(0.66,0.65,0.62,1.0)
    return m

def wood_mat():
    m=bpy.data.materials.new("MAT_Wood"); m.use_nodes=True
    nt=m.node_tree; nodes=nt.nodes; links=nt.links; bsdf=bsdf_of(m)
    def img(f):
        im=bpy.data.images.load(os.path.join(ASSETS,f), check_existing=True)
        t=nodes.new('ShaderNodeTexImage'); t.image=im; return t
    a=img('wood_albedo.png'); links.new(a.outputs['Color'],bsdf.inputs['Base Color'])
    n=img('wood_normal.png'); nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=0.6
    links.new(n.outputs['Color'],nm.inputs['Color']); links.new(nm.outputs['Normal'],bsdf.inputs['Normal'])
    r=img('wood_rough.png'); links.new(r.outputs['Color'],bsdf.inputs['Roughness'])
    m.diffuse_color=(0.5,0.35,0.2,1.0)
    return m

def grass_mat():
    m=bpy.data.materials.new("MAT_Grass"); m.use_nodes=True
    nt=m.node_tree; nodes=nt.nodes; links=nt.links; bsdf=bsdf_of(m)
    tc=nodes.new('ShaderNodeTexCoord')
    mp=nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(22,22,1)
    links.new(tc.outputs['Generated'],mp.inputs['Vector'])
    a=nodes.new('ShaderNodeTexImage')
    a.image=bpy.data.images.load(os.path.join(ASSETS,'grasslight-big.jpg'),check_existing=True)
    links.new(mp.outputs['Vector'],a.inputs['Vector'])
    links.new(a.outputs['Color'],bsdf.inputs['Base Color'])
    n=nodes.new('ShaderNodeTexImage')
    n.image=bpy.data.images.load(os.path.join(ASSETS,'grasslight-big-nm.jpg'),check_existing=True)
    links.new(mp.outputs['Vector'],n.inputs['Vector'])
    nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=0.55
    links.new(n.outputs['Color'],nm.inputs['Color']); links.new(nm.outputs['Normal'],bsdf.inputs['Normal'])
    bsdf.inputs['Roughness'].default_value=0.92
    m.diffuse_color=(0.18,0.32,0.12,1.0)
    return m

def noise_mat(name, c0, c1, scale, detail, bump, rough, metallic=0.0, alpha=1.0, transmission=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; nodes=nt.nodes; links=nt.links; bsdf=bsdf_of(m)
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

def simple_mat(name, color, rough, metallic=0.0, alpha=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bsdf=bsdf_of(m)
    bsdf.inputs['Base Color'].default_value=(*color,1.0)
    bsdf.inputs['Roughness'].default_value=rough; bsdf.inputs['Metallic'].default_value=metallic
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

H, TOP_W, BOT_W, HALF_L = 60.0, 6.0, 51.0, 60.0
queue=[]

def s01_cleanup():
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    sc=bpy.context.scene; sc.unit_settings.system='METRIC'; sc.unit_settings.length_unit='METERS'
    # 三个高空俯瞰机位，避开入水与撞墙
    make_camera("CamWide",(115,-150,135),(0,0,12),28)
    make_camera("CamUpstream",(-150,0,120),(12,0,18),30)
    make_camera("CamDown",(155,125,150),(38,0,0),26)
    shot("01_cleanup.png")

def s02_dam():
    col=new_collection("COL_Dam")
    y0,y1=-HALF_L,HALF_L
    v=[(0,y0,0),(BOT_W,y0,0),(TOP_W,y0,H),(0,y0,H),
       (0,y1,0),(BOT_W,y1,0),(TOP_W,y1,H),(0,y1,H)]
    f=[(0,1,5,4),(0,4,7,3),(3,2,6,7),(1,2,6,5),(0,3,2,1),(4,5,6,7)]
    dam=make_mesh("SM_DamBody",v,f,col)
    bev=dam.modifiers.new("EdgeBevel",'BEVEL'); bev.width=1.0; bev.segments=2
    box(col,"SM_Foundation",-3,56,y0,y1,-3,0)
    for yc in (-20,0,20):
        box(col,f"SM_Pier_{yc}",0.5,4.2,yc-1.8,yc+1.8,H,68.0)
    for ya,yb in ((-16,-4),(4,16)):
        box(col,f"SM_Gate_{ya}",3.8,4.3,ya,yb,H,66.0)
    # 倾斜溢流堰面：从坝顶(4,62)向下游(26,30)倾斜，贴合下游坡，非水平板
    for ya,yb in ((-16,-4),(4,16)):
        wv=[(4,ya,62),(26,ya,30),(26,yb,30),(4,yb,62)]
        make_mesh(f"SM_Weir_{ya}", wv, [(0,1,2,3)], col)
    box(col,"SM_CrownRoad",0,TOP_W,y0,y1,H,H+0.8)
    box(col,"SM_Wall",0,1.4,y0,y1,H,H+3.2)
    box(col,"SM_House",0.8,3.6,-6,6,H,H+6.0)
    colr=new_collection("COL_Rail")
    for sx in (0.6,5.4):
        for yv in range(-54,55,6):
            box(colr,f"SM_Post_{sx}_{yv}",sx-0.12,sx+0.12,yv-0.12,yv+0.12,H+0.8,H+2.0)
        for zr in (H+1.3,H+1.9):
            box(colr,f"SM_Rail_{sx}_{zr}",sx-0.1,sx+0.1,-54,54,zr,zr+0.12)
    colt=new_collection("COL_Basin")
    box(colt,"SM_Basin",51,66,-28,28,-3,0)
    box(colt,"SM_Appron",66,86,-34,34,-3,0)
    colw=new_collection("COL_WoodBridge")
    box(colw,"WB_Deck",2.6,3.6,-16,16,67.6,68.2)
    use_cam("CamWide"); shot("02_dam.png")

def s03_terrain():
    col=new_collection("COL_Terrain")
    build_terrain(col)
    use_cam("CamWide"); shot("03_terrain.png")

def s04_water():
    colw=new_collection("COL_Water")
    plane(colw,"SM_Reservoir",-125,0,-85,85,45)
    plane(colw,"SM_Downstream",51,120,-32,32,2)
    use_cam("CamWide"); shot("04_water.png")

def _spawn(name, col, loc, op, **kw):
    op(**kw, location=loc)
    ob=bpy.context.active_object
    ob.name=name
    for c in list(ob.users_collection): c.objects.unlink(ob)
    col.objects.link(ob)
    return ob

def s05_trees():
    colt=new_collection("COL_Trees")
    random.seed(11); n=0
    for _ in range(220):
        side=random.choice([-1,1])
        y=side*random.uniform(38,96)
        x=random.uniform(-120,120)
        if -16 < x < 95: continue
        z=terrain_z(x,y)
        if z < 2: continue
        s=random.uniform(1.5,3.0)
        # 树干：内置圆柱
        _spawn(f"TR_{n}_tr", colt, (x,y,z+1.2*s),
               bpy.ops.mesh.primitive_cylinder_add, vertices=10, radius=0.2*s, depth=2.4*s)
        # 三层圆锥冠（内置圆锥，自带封顶法线，必可见）
        for i,(zb,zt,r) in enumerate([(1.4,3.9,2.2),(3.1,5.3,1.6),(4.7,6.7,1.05)]):
            _spawn(f"TR_{n}_c{i}", colt, (x,y,z+(zb+zt)*s/2),
                   bpy.ops.mesh.primitive_cone_add, vertices=12,
                   radius1=r*s, radius2=0.0, depth=(zt-zb)*s)
        n+=1
    print("TREES_PLACED", n)
    use_cam("CamWide"); shot("05_trees.png")

def s06_materials():
    mc=concrete_mat(); mw=wood_mat()
    mtr=noise_mat("MAT_Rock",(0.18,0.19,0.10),(0.44,0.47,0.27),2.0,3.0,0.6,0.95)
    mgr=grass_mat()
    mwater=noise_mat("MAT_Water",(0.06,0.24,0.50),(0.18,0.44,0.68),2.5,2.0,0.25,0.04,alpha=0.86,transmission=0.2)
    mg=simple_mat("MAT_Green",(0.10,0.34,0.10),0.85)
    mt=simple_mat("MAT_Trunk",(0.26,0.16,0.09),0.9)
    mm=simple_mat("MAT_Metal",(0.58,0.60,0.63),0.3,metallic=0.85)
    ma=simple_mat("MAT_Asphalt",(0.17,0.17,0.17),0.9)
    assign("SM_DamBody",mc); assign_prefix("SM_Pier_",mc); assign("SM_Wall",mc)
    assign_prefix("SM_Weir_",mc); assign("SM_Foundation",mc); assign("SM_Basin",mc)
    assign("SM_House",mc); assign("SM_Appron",mtr); assign("SM_Terrain",mgr)
    assign("SM_Reservoir",mwater); assign("SM_Downstream",mwater)
    assign_prefix("_c",mg); assign_prefix("_tr",mt)
    assign_prefix("SM_Post_",mm); assign_prefix("SM_Rail_",mm); assign_prefix("SM_Gate_",mm)
    assign("SM_CrownRoad",ma); assign_prefix("WB_",mw)
    set_shading('SOLID',mat_color=True); use_cam("CamWide"); shot("06_materials.png")

def s07_lights():
    set_shading('SOLID')
    sc=bpy.context.scene
    sk=bpy.data.lights.new("LGT_Key",type='SUN'); sk.energy=3.5; sk.color=(1.0,0.95,0.84)
    try: sk.angle=math.radians(7)
    except Exception: pass
    key=bpy.data.objects.new("LGT_Key",sk); sc.collection.objects.link(key)
    key.rotation_euler=(math.radians(45),0,math.radians(-35))
    fl=bpy.data.lights.new("LGT_Fill",type='AREA'); fl.energy=900; fl.color=(0.82,0.88,1.0); fl.shape='DISK'; fl.size=80
    fill=bpy.data.objects.new("LGT_Fill",fl); sc.collection.objects.link(fill); fill.location=(-40,-50,110)
    sc.world.use_nodes=True
    wtn=sc.world.node_tree.nodes; wtl=sc.world.node_tree.links
    bg=next(n for n in wtn if n.type=='BACKGROUND')
    env=wtn.new('ShaderNodeTexEnvironment')
    env.image=bpy.data.images.load(os.path.join(ASSETS,'blouberg_sunrise_2_1k.hdr'),check_existing=True)
    wtl.new(env.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=0.85
    use_cam("CamWide"); shot("07_lights.png")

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
        sc.view_settings.exposure=0.1
    except Exception: pass
    def render_to(cam, name):
        use_cam(cam)
        sc.render.filepath=os.path.join(RENDERS,name)
        bpy.ops.render.render(write_still=True)
    render_to("CamWide","gravity_dam_v7_wide.png")
    render_to("CamUpstream","gravity_dam_v7_upstream.png")
    render_to("CamDown","gravity_dam_v7_down.png")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODELS,"gravity_dam_v7.blend"))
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
    except Exception as e: print("STAGE_ERROR",idx[0],repr(e)[:180])
    idx[0]+=1; return g
bpy.app.timers.register(runner, first_interval=3.0)
