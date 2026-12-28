"""Render watak Cagu. Guna: python cagu.py out.png [skala%] [samples]"""
import bpy, bmesh, math, sys, random
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

OUT = sys.argv[1]; SCALE = int(sys.argv[2]); SAMPLES = int(sys.argv[3])
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, col, rough=0.5, metal=0.0, sss=0.0, coat=0.0, sscale=0.25, radius=(1,0.45,0.25)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    for k, v in {"Base Color": (*col, 1), "Roughness": rough, "Metallic": metal,
                 "Subsurface Weight": sss, "Subsurface Scale": sscale,
                 "Subsurface Radius": radius, "Coat Weight": coat, "Coat Roughness": 0.06}.items():
        p.inputs[k].default_value = v
    return m

def obj(name, verts, faces, m, smooth=True, sub=0):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    me.materials.append(m)
    for f in me.polygons: f.use_smooth = smooth
    if sub:
        md = o.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = sub
    return o

def sphere(loc, scale, m, rot=(0,0,0)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    me = bpy.data.meshes.new("sp"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("sp", me); sc.collection.objects.link(o)
    me.materials.append(m)
    for f in me.polygons: f.use_smooth = True
    o.location, o.scale, o.rotation_euler = loc, scale, rot
    return o

def tube(pts, radii, m, seg=16):
    """Tiub lembut melalui titik-titik, hujung ditutup bulat."""
    P = [Vector(p) for p in pts]
    path, rad = [], []
    n = len(P)
    for i in range(n-1):
        p0, p1, p2, p3 = P[max(i-1,0)], P[i], P[i+1], P[min(i+2,n-1)]
        for s in range(10):
            t = s/10
            path.append(0.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
            rad.append(radii[i]*(1-t)+radii[i+1]*t)
    path.append(P[-1]); rad.append(radii[-1])
    verts, faces = [], []
    prev = None
    for i, p in enumerate(path):
        d = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        a = d.orthogonal().normalized() if prev is None else (prev - d*prev.dot(d)).normalized()
        prev = a; b = d.cross(a)
        verts += [p + (a*math.cos(k*math.tau/seg)+b*math.sin(k*math.tau/seg))*rad[i] for k in range(seg)]
    for i in range(len(path)-1):
        for k in range(seg):
            q = i*seg
            faces.append((q+k, q+(k+1)%seg, q+seg+(k+1)%seg, q+seg+k))
    o = obj("tube", verts, faces, m)
    for i in (0, -1): sphere(path[i], (rad[i],)*3, m)
    return o

# ---------------- bahan ----------------
ivory  = mat("keratin", (0.80,0.56,0.24), 0.27, sss=0.45, coat=0.6, sscale=0.18)
white  = mat("mata", (0.90,0.88,0.84), 0.12, coat=1.0)
iris   = mat("iris", (0.25,0.07,0.01), 0.1, coat=1.0)
black  = mat("hitam", (0.004,0.002,0.002), 0.08, coat=1.0)
glint  = mat("kilau", (1,1,1), 0.3)
glint.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value=(1,1,1,1)
glint.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=4
brow   = mat("kening", (0.035,0.012,0.004), 0.55)
mouth  = mat("mulut", (0.045,0.002,0.004), 0.55)
tongue = mat("lidah", (0.55,0.05,0.07), 0.35, sss=0.4, sscale=0.08)
tooth  = mat("gigi", (0.86,0.78,0.55), 0.18, coat=0.6)
gold   = mat("emas", (1.0,0.66,0.20), 0.24, metal=1.0)
loket  = mat("loket", (1.0,0.72,0.26), 0.38, metal=1.0)
loket.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value=(1.0,0.55,0.1,1)
loket.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=0.12
red    = mat("bandana", (0.42,0.006,0.012), 0.75)
dot    = mat("corak", (0.85,0.8,0.7), 0.7)
wood   = mat("kayu", (0.55,0.30,0.10), 0.6)
nailm  = mat("kuku", (0.72,0.27,0.24), 0.12, sss=0.5, coat=1.0, sscale=0.2)
nailw  = mat("hujungkuku", (0.82,0.68,0.45), 0.22, sss=0.4, coat=0.8, sscale=0.1)
skin   = mat("kulit", (0.62,0.27,0.16), 0.46, sss=1.0, sscale=0.16)

# ---------------- ibu jari kaki ----------------
CX, CY = 1.05, -1.55          # tempat Cagu tumbuh
def ell(c, r):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts: v.co = Vector((v.co.x*r[0], v.co.y*r[1], v.co.z*r[2])) + Vector(c)
    me = bpy.data.meshes.new("e"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("e", me); sc.collection.objects.link(o); return o

parts = [ell((-0.5,-0.4,0),(2.55,2.7,1.55)), ell((-0.6,1.6,-0.05),(2.35,2.6,1.45)),
         ell((-0.7,3.8,0.05),(2.55,2.6,1.6)), ell((-0.8,6.2,-0.1),(3.3,2.8,1.9)),
         ell((-4.4,0.2,-0.6),(1.25,2.2,1.05)), ell((-4.5,3.0,-0.6),(1.3,2.8,1.1)),
         ell((-6.8,1.8,-0.75),(1.1,1.9,0.9)), ell((-6.8,4.2,-0.7),(1.15,2.4,0.95)),
         ell((-8.9,3.4,-0.85),(0.95,1.6,0.8)), ell((-8.8,5.4,-0.8),(1.0,2.2,0.85)),
         ell((-3.6,8.2,-0.1),(6.0,3.6,1.75)), ell((-2.4,11.5,0.6),(4.6,4.2,2.6)),
         ell((-2.0,13.8,3.2),(3.0,2.8,4.5))]
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
toe = parts[0]
toe.data.remesh_voxel_size = 0.07; bpy.ops.object.voxel_remesh()
bm = bmesh.new(); bm.from_mesh(toe.data)
for _ in range(12): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.normal_update()
for v in bm.verts:
    p = v.co
    d = math.hypot(p.x-CX, p.y-CY)
    swell = 0.34*math.exp(-((d-0.95)/0.42)**2) if p.z > 0 else 0      # bengkak keliling
    crease = -0.05*sum(math.exp(-((p.y-y)/0.09)**2) for y in (2.55,2.95,3.3)) if p.z>0 else 0
    pore = noise.noise(p*9)*0.012 + noise.noise(p*2.2)*0.02
    v.co += v.normal*(swell+crease+pore)
bm.to_mesh(toe.data); bm.free()
toe.data.materials.clear(); toe.data.materials.append(skin)
for f in toe.data.polygons: f.use_smooth = True
# merah radang
att = toe.data.color_attributes.new("c", "FLOAT_COLOR", "POINT")
for i, v in enumerate(toe.data.vertices):
    d = math.hypot(v.co.x-CX, v.co.y-CY)
    k = min(1, math.exp(-(d/1.55)**4)*1.1) if v.co.z > -0.3 else 0
    n = noise.noise(v.co*1.3)*0.5
    base = Vector((0.60,0.26,0.155))*(1+n*0.22)
    c = base.lerp(Vector((0.52,0.045,0.03)), k*0.92)
    att.data[i].color = (*c, 1)
nt = skin.node_tree
a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "c"
nt.links.new(a.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])

bvh = BVHTree.FromObject(toe, bpy.context.evaluated_depsgraph_get())
def top(x, y):
    h = bvh.ray_cast(Vector((x,y,10)), Vector((0,0,-1)))[0]
    return h.z if h else 0

def nail():
    NU, NV = 48, 48
    V, F, idx = [], [], []
    for j in range(NV+1):
        t = j/NV
        for i in range(NU+1):
            u = i/NU*2-1
            w = 1.72*(1-0.18*t**6)*(0.93+0.07*math.sin(t*math.pi))
            x = -0.62 + u*w
            y0 = -2.55 + 0.55*u*u + 0.32*u          # potongan senget
            y1 = 1.75 - 0.6*u*u
            y = y0 + (y1-y0)*t
            edge = (1-abs(u)**6)
            z = top(x, y) + 0.04 + 0.10*max(edge,0)*min(1, t*8+0.5)
            V.append((x,y,z))
    for j in range(NV):
        for i in range(NU):
            q = j*(NU+1)+i
            F.append((q,q+1,q+NU+2,q+NU+1)); idx.append(1 if j < 7 else 0)
    o = obj("nail", V, F, nailm)
    o.data.materials.append(nailw)
    for p, k in zip(o.data.polygons, idx): p.material_index = k
    s = o.modifiers.new("t","SOLIDIFY"); s.thickness = 0.07; s.offset = 1
    o.modifiers.new("b","SUBSURF").render_levels = 2
nail()

# ---------------- Cagu ----------------
sebelum = set(sc.collection.objects)
YAW = math.radians(24)
def dunia(x, y):
    dx, dy = x-CX, y-CY
    return CX+dx*math.cos(YAW)-dy*math.sin(YAW), CY+dx*math.sin(YAW)+dy*math.cos(YAW)
Z0 = top(CX, CY) - 0.45
H = 3.25
def lerp_tab(tab, x):
    if x <= tab[0][0]: return tab[0][1]
    for (a,va),(b,vb) in zip(tab, tab[1:]):
        if x <= b:
            k = (x-a)/(b-a); k = k*k*(3-2*k)*0.5 + k*0.5
            return va+(vb-va)*k
    return tab[-1][1]
RX = [(0,0.72),(0.12,0.90),(0.35,0.98),(0.55,0.90),(0.70,0.72),(0.82,0.50),(0.92,0.26),(1.0,0.015)]
def rx(t): return lerp_tab(RX, t)
def ry(t): return rx(t)*(0.78-0.25*t)
def bend(t): return 0.85*max(0,t-0.5)**2*2.2         # hujung melengkung tajam
def body(a, t, off=0.0):
    """titik atas badan; a=0 depan, t=ketinggian 0..1"""
    s, c = math.sin(a), math.cos(a)
    x = CX + bend(t) + (rx(t)+off)*s
    y = CY - (ry(t)+off)*c
    return Vector((x, y, Z0 + t*H))
def front(dx, z, off=0.0):
    """titik atas muka: dx dari tengah, z tinggi dunia"""
    t = (z-Z0)/H
    a = math.asin(max(-0.97, min(0.97, dx/rx(t))))
    return body(a, t, off)

NS, NR = 64, 60
V, F = [], []
for j in range(NR+1):
    t = j/NR
    for i in range(NS):
        V.append(body(i/NS*math.tau, t))
for j in range(NR):
    for i in range(NS):
        q = j*NS
        F.append((q+i, q+(i+1)%NS, q+NS+(i+1)%NS, q+NS+i))
F.append(tuple(range(NS))[::-1])
obj("cagu", V, F, ivory, sub=1)
# garis-garis kuku
ridge = mat("garis", (0.55,0.33,0.10), 0.35, sss=0.3, coat=0.5)
for a in (-1.05, 1.0, 1.3):
    tube([body(a, t, -0.012) for t in (0.18,0.35,0.5,0.62)], [0.008,0.024,0.022,0.006], ridge)

# mata
EZ = Z0 + 0.56*H
for s in (-1, 1):
    c = front(s*0.36, EZ, -0.10)
    R = 0.295 if s < 0 else 0.27
    sphere(c, (R, R*0.8, R), white)
    ic = c + Vector((-s*0.05, -R*0.72, -0.045))
    sphere(ic, (0.135,0.07,0.135), iris)
    sphere(ic+Vector((0,-0.055,0)), (0.078,0.028,0.078), black)
    sphere(ic+Vector((-0.045,-0.083,0.047)), (0.030,0.012,0.030), glint)
    # kelopak garang: separuh sfera condong ke tengah
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,0.30),
                           plane_no=(s*-0.36,0,1), clear_inner=True)
    me = bpy.data.meshes.new("lid"); bm.to_mesh(me); bm.free(); me.materials.append(ivory)
    for f in me.polygons: f.use_smooth = True
    o = bpy.data.objects.new("lid", me); sc.collection.objects.link(o)
    o.location = c; o.scale = (R*1.07, R*0.87, R*1.07)
    # kening tebal
    y = c.y - R*0.95
    tube([(c.x-s*0.30, y-0.02, EZ+0.12 if s else 0), (c.x, y-0.05, EZ+0.27), (c.x+s*0.30, y+0.14, EZ+0.37)],
         [0.075,0.095,0.04], brow)

# mulut menjerit (mengikut lengkung muka)
def patch(upper, lower, m, off, n=30, k=10):
    V, F = [], []
    for j in range(k+1):
        for i in range(n+1):
            u = i/n*2-1
            z = lower(u) + (upper(u)-lower(u))*j/k
            V.append(front(u*0.50, z, off))
    for j in range(k):
        for i in range(n):
            q = j*(n+1)+i
            F.append((q,q+1,q+n+2,q+n+1))
    return obj("p", V, F, m)
MZ = Z0 + 0.375*H
up = lambda u: MZ + 0.07 - 0.17*u*u
lo = lambda u: MZ - 0.42*(1-u*u)**0.7 - 0.10*u*u - 0.005
patch(up, lo, mouth, 0.012)
patch(lambda u: lo(u)+0.14*(1-u*u)**2, lambda u: lo(u)+0.01, tongue, 0.028)
for edge in (up, lo):
    pts = [front(u*0.50, edge(u), 0.03) for u in (-1,-0.7,-0.35,0,0.35,0.7,1)]
    tube(pts, [0.035,0.045,0.048,0.05,0.048,0.045,0.035], ivory)
def fang(u, edge, d, size, m):
    p = front(u*0.50, edge(u) - d*0.035, 0.05)
    tube([p, p+Vector((0,-0.01,-d*size*0.55)), p+Vector((0,0,-d*size))], [size*0.45,size*0.34,0.012], m, 10)
for u, s in ((-0.66,0.19),(-0.36,0.12),(-0.12,0.13),(0.12,0.13),(0.62,0.19)): fang(u, up, 1, s, tooth)
fang(0.37, up, 1, 0.14, gold)                         # gigi emas
for u in (-0.45,-0.15,0.2,0.5): fang(u, lo, -1, 0.11, tooth)
# pencungkil gigi
p = front(-0.45, MZ-0.10, 0.04)
tube([p, p+Vector((-0.80,-0.25,-0.22))], [0.028,0.018], wood, 10)
# parut pada pipi
scar = mat("parut", (0.35,0.05,0.04), 0.4)
zc = MZ + 0.14
tube([front(0.54,zc+0.20,0.008), front(0.66,zc,0.012), front(0.72,zc-0.18,0.008)], [0.01,0.022,0.01], scar)
for dz, dx in ((0.10,0.60),(-0.06,0.68)):
    tube([front(dx-0.08,zc+dz-0.04,0.012), front(dx+0.07,zc+dz+0.04,0.012)], [0.014,0.014], scar)

# bandana
def band(t0, t1, m, off):
    V, F = [], []
    N = 96
    for j in range(9):
        for i in range(N):
            a = i/N*math.tau
            t = t0 + (t1-t0)*j/8 + 0.022*math.sin(a) + 0.008*math.cos(a)   # senget sikit
            V.append(body(a, t, off + 0.025*math.sin(j/8*math.pi)))
    for j in range(8):
        for i in range(N):
            q = j*N
            F.append((q+i, q+(i+1)%N, q+N+(i+1)%N, q+N+i))
    obj("band", V, F, m, sub=1)
band(0.675, 0.775, red, 0.035)
for i in range(11):
    a = -1.5 + i*0.3
    t = 0.725 + 0.022*math.sin(a) + 0.008*math.cos(a)
    sphere(body(a, t + (0.018 if i%2 else -0.018), 0.064), (0.022,)*3, dot)
k = body(1.55, 0.735, 0.09)
sphere(k, (0.17,0.15,0.14), red)
tube([k, k+Vector((0.42,0.05,0.10)), k+Vector((0.80,0.1,-0.08))], [0.09,0.13,0.015], red)
tube([k, k+Vector((0.30,0.1,-0.22)), k+Vector((0.55,0.15,-0.60))], [0.09,0.12,0.015], red)

# rantai emas
for i in range(27):
    a = -1.75 + 3.5*i/26
    t = 0.185 + 0.06*(a/1.75)**2
    p = body(a, t, 0.075); q = body(a+0.05, 0.185+0.06*((a+0.05)/1.75)**2, 0.075)
    bpy.ops.mesh.primitive_torus_add(location=p, major_radius=0.082, minor_radius=0.028)
    o = bpy.context.object; o.data.materials.append(gold)
    d = (q-p).normalized()
    n = Vector((math.sin(a), -math.cos(a), 0))
    o.rotation_mode = "QUATERNION"
    from mathutils import Matrix
    zax = n if i % 2 == 0 else d.cross(n).normalized()
    yax = zax.cross(d).normalized()
    o.rotation_quaternion = Matrix((d, yax, zax)).transposed().to_quaternion()
m0 = body(0, 0.185, 0.12) + Vector((0,0,-0.24))
bpy.ops.mesh.primitive_cylinder_add(location=m0, radius=0.22, depth=0.07, rotation=(math.pi/2,0,0), vertices=64)
o = bpy.context.object; o.data.materials.append(loket)
o.modifiers.new("b","BEVEL").width = 0.02
cu = bpy.data.curves.new("C","FONT"); cu.body = "C"; cu.size = 0.30; cu.extrude = 0.02
cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.offset = 0.008
t = bpy.data.objects.new("C",cu); sc.collection.objects.link(t)
t.location = m0+Vector((0,-0.05,0)); t.rotation_euler = (math.pi/2,0,0); cu.materials.append(black)

# tangan: kiri genggam penumbuk, kanan pegang tepi kulit
def fist(c, s):
    sphere(c, (0.25,0.23,0.23), ivory)
    for i in range(4):
        sphere(c+Vector((s*(-0.16+0.108*i), -0.19, 0.05)), (0.062,0.085,0.10), ivory)
    tube([c+Vector((-s*0.2,-0.14,-0.05)), c+Vector((0,-0.27,-0.08)), c+Vector((s*0.10,-0.25,-0.06))], [0.08,0.075,0.065], ivory)
sh = body(-1.45, 0.34, -0.08)
h = sh + Vector((-0.62,-0.42,0.62))
tube([sh, sh+Vector((-0.55,-0.15,-0.02)), h+Vector((0,0,-0.18))], [0.17,0.13,0.11], ivory)
fist(h, 1)
sh = body(1.40, 0.30, -0.08)
hx, hy = CX+1.20, CY-0.72
hz = top(*dunia(hx,hy))+0.12
tube([sh, sh+Vector((0.45,-0.25,0.08)), (hx, hy+0.05, hz+0.06)], [0.17,0.12,0.11], ivory)
sphere((hx,hy,hz), (0.21,0.2,0.13), ivory)
for i in range(4):
    x = hx - 0.17 + 0.115*i
    tube([(x,hy-0.05,hz+0.02), (x+0.02,hy-0.27,top(*dunia(x,hy-0.27))+0.09), (x+0.03,hy-0.40,top(*dunia(x,hy-0.4))+0.02)],
         [0.065,0.06,0.045], ivory, 10)

bpy.context.view_layer.update()
from mathutils import Matrix
M = Matrix.Translation((CX,CY,0)) @ Matrix.Rotation(YAW,4,"Z") @ Matrix.Translation((-CX,-CY,0))
for o in set(sc.collection.objects)-sebelum:
    o.matrix_world = M @ o.matrix_world
# ---------------- kamera, cahaya, latar ----------------
jubin = [mat("jubin%d"%i, c, 0.16, coat=0.5) for i, c in enumerate(((0.030,0.105,0.115),(0.045,0.145,0.150)))]
for i in range(-9, 10):
    for j in range(-5, 18):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(i*2.6, j*2.6, -1.95))
        o = bpy.context.object; o.scale = (2.5, 2.5, 0.3); o.data.materials.append(jubin[(i+j)%2])
for i in range(46):
    lampu = mat("bokeh%d"%i, (0,0,0), 1)
    q = lampu.node_tree.nodes["Principled BSDF"]
    q.inputs["Emission Color"].default_value = (*random.choice([(1,0.55,0.2),(0.2,0.8,1),(1,0.25,0.15)]),1)
    q.inputs["Emission Strength"].default_value = random.uniform(1.5,5)
    sphere((random.uniform(-32,6), random.uniform(24,40), random.uniform(-1,22)), (random.uniform(0.12,0.3),)*3, lampu)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
nt = w.node_tree
tc = nt.nodes.new("ShaderNodeTexCoord")
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.5
rmp = nt.nodes.new("ShaderNodeValToRGB")
e = rmp.color_ramp.elements
e[0].position = 0.35; e[0].color = (0.006,0.018,0.028,1)
e[1].position = 0.72; e[1].color = (0.030,0.105,0.120,1)
nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
nt.links.new(nz.outputs["Fac"], rmp.inputs["Fac"])
nt.links.new(rmp.outputs["Color"], nt.nodes["Background"].inputs["Color"])

target = Vector((CX-0.55, CY+0.3, Z0+1.15))
cam = bpy.data.cameras.new("c"); cam.lens = 62
co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = target + Vector((6.0, -13.6, 6.2))
co.rotation_euler = (target-co.location).to_track_quat("-Z","Y").to_euler()
cam.dof.use_dof = True; cam.dof.aperture_fstop = 0.3
cam.dof.focus_distance = (front(0, EZ, 0.15)-co.location).length

def area(loc, power, color, size):
    l = bpy.data.lights.new("l","AREA"); l.energy = power; l.color = color; l.size = size
    o = bpy.data.objects.new("l",l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (target-Vector(loc)).to_track_quat("-Z","Y").to_euler()
area((-4.5,-6,6.5), 620, (1.0,0.86,0.70), 3.5)      # utama
area((6,-5,1.5), 130, (0.55,0.75,1.0), 4)          # isi
area((5,3.5,4), 380, (1.0,0.20,0.12), 2)           # tepi merah
area((-5,3,4.5), 550, (0.15,0.75,1.0), 2)          # tepi biru

r = sc.render
r.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, SCALE
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
r.filepath = OUT
bpy.ops.render.render(write_still=True)
