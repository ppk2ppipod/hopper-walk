# Nighthawks — Blender 모델링 · 조명 굽기 · GLB 내보내기
# 실행:  blender -b -P tools/blender/nighthawks.py -- preview   (원작 시점에서 한 장 렌더)
#        blender -b -P tools/blender/nighthawks.py -- bake      (빛을 표면에 굽고 assets/nighthawks.glb 로 내보냄)
import bpy, bmesh, math, os, sys
from mathutils import Vector, Quaternion

MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'preview'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = bpy.context.collection

# ---------------------------------------------------------------- 재질
def hexrgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]      # sRGB → 선형

MATS = {}
TEX = {}
def mat(name, hx, vary=0.10, scale=3.0, emit=0.0, tex=None, tscale=0.5, amount=0.22):
    """무광의 칠한 면. 넓고 옅은 얼룩으로 색이 조금씩 달라진다 (유화의 색면)."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes.get('Principled BSDF')
    c = hexrgb(hx)
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = scale; noise.inputs['Detail'].default_value = 3.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[0].color = [x * (1 - vary) for x in c] + [1]
    ramp.color_ramp.elements[1].color = [min(1, x * (1 + vary)) for x in c] + [1]
    nt.links.new(noise.outputs['Fac'] if 'Fac' in noise.outputs else noise.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    if tex:      # ComfyUI로 그린 붓 자국: 상자 투영으로 입히고, 밝기만 색면에 곱한다
        if tex not in TEX: TEX[tex] = bpy.data.images.load(os.path.join(HERE, 'tex_%s.png' % tex)); TEX[tex].colorspace_settings.name = 'Non-Color'
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (tscale, tscale, tscale)
        it = nt.nodes.new('ShaderNodeTexImage'); it.image = TEX[tex]; it.projection = 'BOX'; it.projection_blend = 0.2
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.25; mr.inputs[2].default_value = 0.75; mr.inputs[3].default_value = 1 - amount; mr.inputs[4].default_value = 1 + amount
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], it.inputs['Vector'])
        nt.links.new(it.outputs['Color'], mr.inputs[0]); nt.links.new(mr.outputs[0], hs.inputs['Value']); nt.links.new(ramp.outputs['Color'], hs.inputs['Color'])
        nt.links.new(hs.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.92
    for k in ('Specular IOR Level', 'Specular'):
        if k in bsdf.inputs: bsdf.inputs[k].default_value = 0.15
    if emit > 0:
        for k in ('Emission Color', 'Emission'):
            if k in bsdf.inputs: bsdf.inputs[k].default_value = c + [1]
        if 'Emission Strength' in bsdf.inputs: bsdf.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m

# ---------------------------------------------------------------- 형태 도구
def finish(o, m, grp, smooth=False):
    o.data.materials.clear(); o.data.materials.append(m); o['grp'] = grp
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o

def box(name, x0, x1, y0, y1, z0, z1, m, grp, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name; o.scale = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2
    return finish(o, m, grp)

def cyl(name, x, y, z0, z1, r, m, grp, seg=28, r2=None, smooth=True):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r if r2 is None else r2, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name
    finish(o, m, grp, smooth)
    if smooth:
        e = o.modifiers.new('es', 'EDGE_SPLIT'); e.split_angle = math.radians(40)
    return o

def ball(name, x, y, z, r, m, grp, sx=1, sy=1, sz=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=r, location=(x, y, z))
    o = bpy.context.object; o.name = name; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, grp, True)

def poly(name, pts, z0, z1, m, grp):
    """평면 다각형을 z0~z1로 세운 기둥 (바닥·천장·보도 등)."""
    bm = bmesh.new(); vs = [bm.verts.new((p[0], p[1], z0)) for p in pts]; f = bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if z1 > z0:
        s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = z1 - z0; s.offset = 1.0
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    if o.data.polygons and o.data.polygons[0].normal.z < 0: o.data.flip_normals()
    return finish(o, m, grp)

def strip(name, pts, z0, z1, m, grp, thick=0.0, closed=False):
    """꺾은선을 따라 세운 벽."""
    bm = bmesh.new(); lo = [bm.verts.new((p[0], p[1], z0)) for p in pts]; hi = [bm.verts.new((p[0], p[1], z1)) for p in pts]
    n = len(pts)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if thick > 0:
        s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = thick; s.offset = 0.0
    return finish(o, m, grp)

# ---------------------------------------------------------------- 인물: 메타볼로 빚은 매끈한 몸
def capsule(mb, a, b, r):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    e = mb.elements.new(type='CAPSULE'); e.co = (a + b) / 2; e.radius = r * 1.9; e.size_x = max(0.001, L / 2)
    e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized()) if L > 1e-5 else Quaternion()
    return e
def ellip(mb, c, rx, ry, rz, rot=None):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = 2.0; e.size_x = rx; e.size_y = ry; e.size_z = rz
    if rot: e.rotation = rot
    return e
def metaobj(name, build, m, at, yaw):
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.022; mb.threshold = 0.6
    build(mb)
    o = bpy.data.objects.new(name, mb); col.objects.link(o); o.location = at; o.rotation_euler = (0, 0, yaw)
    o.data.materials.append(m)
    return o

def figure(name, at, yaw, pose, cloth, skin, hair=None, hat=None, bare_arms=False, cap=None):
    """앉거나 숙인 사람. 앞쪽은 -Y. 옷·살·머리칼을 따로 빚어 서로 다른 색면이 되게 한다."""
    P = pose
    def cloth_part(mb):
        ellip(mb, P['chest'], 0.185, 0.115, 0.215, P.get('lean')); ellip(mb, P['belly'], 0.165, 0.115, 0.17, P.get('lean'))
        ellip(mb, P['hips'], 0.175, 0.14, 0.12)
        for s in (-1, 1):
            hip = (s * 0.095, P['hips'][1], P['hips'][2] - 0.02); knee = (s * P['kneeX'], P['knee'][1], P['knee'][2]); foot = (s * P['kneeX'], P['foot'][1], P['foot'][2])
            capsule(mb, hip, knee, 0.085); capsule(mb, knee, foot, 0.062)
            if not bare_arms:
                sh = (s * 0.215, P['sh'][1], P['sh'][2]); el = (s * P['elX'], P['el'][1], P['el'][2]); ha = (s * P['haX'], P['ha'][1], P['ha'][2])
                capsule(mb, sh, el, 0.058); capsule(mb, el, ha, 0.048)
    def skin_part(mb):
        ellip(mb, P['head'], 0.092, 0.108, 0.122); capsule(mb, P['neck0'], P['neck1'], 0.048)
        for s in (-1, 1):
            ha = (s * P['haX'], P['ha'][1], P['ha'][2]); ellip(mb, ha, 0.045, 0.055, 0.03)
            if bare_arms:
                sh = (s * 0.2, P['sh'][1], P['sh'][2]); el = (s * P['elX'], P['el'][1], P['el'][2])
                capsule(mb, sh, el, 0.042); capsule(mb, el, ha, 0.036)
    objs = [metaobj(name + '_cloth', cloth_part, cloth, at, yaw), metaobj(name + '_skin', skin_part, skin, at, yaw)]
    hx, hy, hz = P['head']
    def place(o):
        o.parent = None; o.location = Vector(at) + Vector((math.cos(yaw) * o.location.x - math.sin(yaw) * o.location.y, math.sin(yaw) * o.location.x + math.cos(yaw) * o.location.y, o.location.z)); o.rotation_euler = (0, 0, yaw); return o
    if hair:
        place(ball(name + '_hair', hx, hy + 0.022, hz + 0.02, 0.112, hair, 'fig', 0.95, 1.0, 1.0))
    if hat:      # 중절모: 낮은 원통 + 넓은 챙
        place(cyl(name + '_hatc', hx, hy, hz + 0.075, hz + 0.19, 0.105, hat, 'fig', r2=0.094))
        place(cyl(name + '_hatb', hx, hy, hz + 0.07, hz + 0.085, 0.185, hat, 'fig'))
    if cap:      # 주방 모자
        place(cyl(name + '_cap', hx, hy, hz + 0.085, hz + 0.19, 0.098, cap, 'fig', r2=0.104))
    return objs

SIT = dict(chest=(0, -0.05, 1.27), belly=(0, -0.02, 1.02), hips=(0, 0.02, 0.84), head=(0, -0.12, 1.60), neck0=(0, -0.06, 1.42), neck1=(0, -0.10, 1.52),
           sh=(0, -0.05, 1.38), el=(0, -0.26, 1.16), elX=0.27, ha=(0, -0.44, 1.19), haX=0.10, knee=(0, -0.36, 0.80), kneeX=0.11, foot=(0, -0.30, 0.30),
           lean=Quaternion((1, 0, 0), math.radians(-14)))
BEND = dict(chest=(0, -0.22, 1.20), belly=(0, -0.08, 1.02), hips=(0, 0.04, 0.90), head=(0, -0.40, 1.42), neck0=(0, -0.30, 1.30), neck1=(0, -0.36, 1.38),
            sh=(0, -0.26, 1.28), el=(0, -0.36, 1.06), elX=0.26, ha=(0, -0.42, 0.90), haX=0.16, knee=(0, 0.0, 0.50), kneeX=0.10, foot=(0, 0.04, 0.02),
            lean=Quaternion((1, 0, 0), math.radians(-40)))

# ---------------------------------------------------------------- 장면
Y0 = 0.14                                   # 보도 높이
C = dict(wall='#dcd28c', ceil='#efe9c4', floor='#7f8866', tile='#1c3a30', fascia='#27493c', sill='#2f5a48', cherry='#6e3019', cherryT='#8b4a2a',
         stool='#7a4424', metal='#a9aca0', door='#b9893c', walk='#93a593', curb='#566a5e', road='#232d2b', brick='#6c2c22', shop='#254438',
         pane='#0d1614', shade='#3a5f47', trim='#4a332a', cup='#e2dfd0', suit='#262d38', suit2='#232a3a', red='#a92e26', white='#d6d2c2',
         skin='#cf9c7c', skinW='#e0b79a', hairR='#a4532a', hairB='#b08a4a', hat='#8d8e86', hat2='#3b3c40', sign='#1b3229')
TEXOF = dict(wall='plaster', ceil='plaster', floor='plaster', walk='plaster', road='plaster', tile='green', fascia='green', sill='green', shop='green', sign='green', brick='brick', cherry='wood', cherryT='wood', stool='wood', door='wood')
M = {k: mat(k, v, tex=TEXOF.get(k), tscale=(0.35 if k == 'brick' else 0.5), amount=(0.3 if k == 'brick' else 0.2)) for k, v in C.items()}

# 보도(모퉁이가 둥글다)와 도로
arc = [(-8 + 3 * math.cos(math.pi / 2 + i * math.pi / 24), -0.3 - 3 * math.sin(math.pi / 2 + i * math.pi / 24)) for i in range(13)]
poly('walk', [(30, -3.3)] + arc + [(-11, 10.5), (30, 10.5)], 0, Y0, M['walk'], 'ground')
box('road', -40, 40, -16, 36, -0.3, 0.0, M['road'], 'far')
box('walk_far', -60, 40, 19.5, 34, 0, Y0, M['walk'], 'ground')

# 식당의 윤곽: 긴 앞 유리 → 둥근 모서리 → 비스듬한 뒤 유리 → 뒷벽
cx, cy, R = -4.0, 2.2, 2.2
OUT = [(12, 0), (cx, 0)] + [(cx + R * math.cos(math.radians(90 + i * 7.75)), cy - R * math.sin(math.radians(90 + i * 7.75))) for i in range(1, 21)] + [(1.5, 6.6)]
strip('base', OUT, Y0, 0.95, M['tile'], 'shell', thick=0.22)
strip('sill', OUT, 0.95, 1.0, M['sill'], 'shell', thick=0.30)
strip('fascia', OUT, 3.3, 4.12, M['fascia'], 'shell', thick=0.26)
strip('trim', OUT, 3.26, 3.32, M['sill'], 'shell', thick=0.34)
RING = OUT + [(12, 6.6)]
poly('floor', RING, Y0, Y0 + 0.02, M['floor'], 'interior')
poly('ceil', RING, 3.3, 3.34, M['ceil'], 'interior')
poly('roof', [(p[0], p[1]) for p in RING], 4.1, 4.16, M['fascia'], 'shell')
box('backwall', 1.5, 12.2, 6.6, 6.85, Y0, 3.3, M['wall'], 'interior')
box('endwall', 12.0, 12.2, 0, 6.6, Y0, 4.12, M['wall'], 'interior')
for i, (x, y) in enumerate([(4.3, 0), (9.2, 0), (cx, 0), OUT[-2]]):
    box(f'mull{i}', x - 0.045, x + 0.045, y - 0.045, y + 0.045, 0.95, 3.3, M['fascia'], 'shell')
box('sign', 1.0, 9.8, -0.17, -0.14, 3.42, 4.02, M['sign'], 'shell')
GOLD = mat('gold', '#c9b06a')
for (a0, a1, b0, b1) in [(1.0, 9.8, 3.42, 3.45), (1.0, 9.8, 3.99, 4.02), (1.0, 1.03, 3.42, 4.02), (9.77, 9.8, 3.42, 4.02)]: box('signB', a0, a1, -0.185, -0.17, b0, b1, GOLD, 'shell')
for i in range(9): box('signL%d' % i, 1.9 + i * 0.82 + (0.5 if i > 3 else 0), 2.45 + i * 0.82 + (0.5 if i > 3 else 0), -0.185, -0.17, 3.58, 3.86, GOLD, 'shell')
# 카운터(가운데가 빈 긴 고리)와 의자
for i, (x0, x1, y0, y1) in enumerate([(-3.2, 10.4, 1.4, 2.0), (-0.6, 10.4, 4.0, 4.6), (-3.2, -2.6, 2.0, 3.4), (9.8, 10.4, 2.0, 4.0)]):
    box(f'ctr{i}', x0, x1, y0, y1, Y0, 1.08, M['cherry'], 'props', bevel=0.02)
    box(f'ctrT{i}', x0 - 0.07, x1 + 0.07, y0 - 0.07, y1 + 0.07, 1.08, 1.14, M['cherryT'], 'props', bevel=0.02)
poly('ctrDiag', [(-3.2, 3.4), (-2.6, 3.1), (-0.6, 4.0), (-0.6, 4.67)], Y0, 1.14, M['cherry'], 'props')
STOOLS = [(-2, 0.85), (-0.6, 0.85), (0.8, 0.85), (2.2, 0.85), (3.6, 0.85), (5, 0.85), (6.4, 0.85), (7.8, 0.85), (1.4, 5.25), (2.5, 5.25), (3.6, 5.25), (4.7, 5.25), (5.8, 5.25), (7, 5.25)]
for i, (x, y) in enumerate(STOOLS):
    cyl(f'stoolP{i}', x, y, Y0, Y0 + 0.6, 0.04, M['metal'], 'props', seg=12); cyl(f'stoolS{i}', x, y, Y0 + 0.6, Y0 + 0.68, 0.18, M['stool'], 'props')
# 뒷벽의 커피 통 둘, 받침 선반, 문
box('shelf', 6.6, 9.2, 5.9, 6.55, Y0, 1.1, M['cherry'], 'props', bevel=0.02)
for i, x in enumerate((7.4, 8.3)):
    cyl(f'urn{i}', x, 6.2, 1.1, 1.86, 0.24, M['metal'], 'props'); ball(f'urnT{i}', x, 6.2, 1.86, 0.24, M['metal'], 'props', 1, 1, 0.45); cyl(f'urnK{i}', x, 6.2, 1.96, 2.06, 0.05, M['metal'], 'props', seg=12)
box('door', 10.3, 11.5, 6.56, 6.6, Y0, 2.5, M['door'], 'interior'); box('doorW', 10.65, 11.15, 6.54, 6.57, 1.45, 2.15, M['wall'], 'interior')
for i, (x, y) in enumerate([(-0.3, 1.6), (3.9, 4.4), (4.5, 4.35), (6.0, 1.7), (2.0, 4.3)]):
    cyl(f'cup{i}', x, y, 1.14, 1.215, 0.045, M['cup'], 'props', seg=14)
for i, (x, y) in enumerate([(1.6, 1.7), (7.2, 4.3)]):
    box(f'nap{i}', x - 0.07, x + 0.07, y - 0.05, y + 0.05, 1.14, 1.3, M['metal'], 'props'); cyl(f'salt{i}', x + 0.2, y, 1.14, 1.24, 0.025, M['cup'], 'props', seg=10)

# 길 건너: 아래층은 텅 빈 진열창의 짙은 가게들, 위층은 붉은 벽돌과 초록 차양
box('brick', -52, 30, 20, 32, 4.3, 10.4, M['brick'], 'far'); box('cornice', -52.3, 30.3, 19.7, 32.3, 9.9, 10.4, M['trim'], 'far')
box('shop', -52, 30, 20, 32, Y0, 4.3, M['shop'], 'far')
for i in range(22):
    x = -51 + (i + 0.5) * (80 / 22)
    box(f'win{i}', x - 0.62, x + 0.62, 19.93, 20.0, 5.6, 7.9, M['pane'], 'far'); box(f'winS{i}', x - 0.76, x + 0.76, 19.86, 20.0, 5.44, 5.6, M['trim'], 'far')
    if (i * 5 + 1) % 4: box(f'shd{i}', x - 0.62, x + 0.62, 19.9, 19.94, 7.9 - 2.3 * [0.35, 0.5, 0.65][i % 3], 7.9, M['shade'], 'far')
x = -51
while x < 29:
    box(f'sw{x}', x + 0.5, x + 4.6, 19.93, 20.0, 0.95, 3.5, M['pane'], 'far'); box(f'sd{x}', x + 5.2, x + 6.5, 19.93, 20.0, 0.3, 3.3, M['pane'], 'far'); x += 7.2
box('dark_r', 16, 60, 9, 40, 0, 13, M['pane'], 'far')

# 인물 넷
figure('man', (-0.6, 0.85, Y0 - 0.14 + 0.02), math.pi, SIT, M['suit'], M['skin'], hat=M['hat'])
figure('gent', (3.6, 5.25, Y0 - 0.12), 0, SIT, M['suit2'], M['skin'], hat=M['hat'])
figure('lady', (4.7, 5.25, Y0 - 0.12), 0, dict(SIT, el=(0, -0.30, 1.14), ha=(0, -0.40, 1.34), haX=0.06, elX=0.20), M['red'], M['skinW'], hair=M['hairR'], bare_arms=True)
figure('cook', (6.5, 3.15, Y0), math.radians(125), BEND, M['white'], M['skin'], hair=M['hairB'], cap=M['white'])

# 유리 (굽지 않는다 — 앱에서 따로 그린다)
GL = bpy.data.materials.new('glass'); GL.use_nodes = True
strip('glass', OUT, 1.0, 3.3, GL, 'glass')

# 실내의 형광등: 천장 아래에 숨은 길쭉한 면광원
def area(name, x, y, sx, sy, watts):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = watts; L.color = (1.0, 0.95, 0.70)
    o = bpy.data.objects.new(name, L); col.objects.link(o); o.location = (x, y, 3.24); return o
area('L1', 1.0, 3.2, 6.0, 1.6, 620); area('L2', 7.5, 3.2, 5.0, 1.6, 480); area('L0', -3.6, 2.4, 1.6, 1.6, 150)
SL = bpy.data.lights.new('street', 'AREA'); SL.size = 8; SL.energy = 900; SL.color = (0.78, 0.90, 0.84)
so = bpy.data.objects.new('street', SL); col.objects.link(so); so.location = (-14, 8, 9); so.rotation_euler = (math.radians(62), 0, math.radians(-8))
W = bpy.data.worlds.new('night'); W.use_nodes = True; scene.world = W
bg = W.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.030, 0.056, 0.064, 1); bg.inputs[1].default_value = 1.0

# 메타볼을 메시로
bpy.ops.object.select_all(action='DESELECT')
for o in list(scene.objects):
    if o.type == 'META':
        bpy.context.view_layer.objects.active = o; o.select_set(True)
if bpy.context.selected_objects:
    bpy.ops.object.convert(target='MESH')
    for o in bpy.context.selected_objects:
        o['grp'] = 'fig'
        for p in o.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- 렌더 설정
scene.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    scene.cycles.device = 'GPU'
except Exception as e:
    print('GPU 설정 실패, CPU로 진행:', e)
scene.cycles.samples = 96 if MODE == 'preview' else 160
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = 0.0

if MODE == 'preview':
    GL.node_tree.nodes.clear()                       # 미리보기에서는 유리를 뺀다(빛 계산을 가리지 않게)
    for o in scene.objects:
        if o.get('grp') == 'glass': o.hide_render = True
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); col.objects.link(co); scene.camera = co
    co.location = (-5.2, -9.0, 1.7); tgt = Vector((1.4, 3.6, 1.9)); co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
    cam.sensor_fit = 'VERTICAL'; cam.angle_y = math.radians(44)
    scene.render.resolution_x = 1280; scene.render.resolution_y = 720
    out = os.path.join(ROOT, '_local', 'test', 'blender_preview.png'); scene.render.filepath = out; scene.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('PREVIEW_OK', out)

# ---------------------------------------------------------------- 굽기와 내보내기
if MODE == 'bake':
    for o in scene.objects:
        if o.get('grp') == 'glass': o.hide_render = True
    SIZES = dict(ground=2048, shell=2048, interior=2048, props=2048, far=2048, fig=1024)
    baked = []
    for grp, size in SIZES.items():
        objs = [o for o in scene.objects if o.type == 'MESH' and o.get('grp') == grp]
        if not objs: continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.convert(target='MESH')                       # 수정자 적용
        bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; ob.name = 'nh_' + grp
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
        bpy.ops.object.mode_set(mode='OBJECT')
        img = bpy.data.images.new('nh_' + grp, size, size, alpha=False)
        for slot in ob.material_slots:
            nt = slot.material.node_tree; n = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = img
            for x in nt.nodes: x.select = False
            n.select = True; nt.nodes.active = n
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type='COMBINED', margin=10, use_clear=True)
        path = os.path.join(ROOT, '_local', 'test', 'bake_%s.png' % grp); img.filepath_raw = path; img.file_format = 'PNG'; img.save()
        baked.append((ob, img)); print('BAKED', grp, len(ob.data.polygons), 'faces')
    # 구운 그림을 그대로 보여 주는 재질로 바꾼다
    for ob, img in baked:
        m = bpy.data.materials.new(ob.name + '_m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        it = nt.nodes.new('ShaderNodeTexImage'); it.image = img; nt.links.new(it.outputs['Color'], b.inputs['Base Color'])
        ob.data.materials.clear(); ob.data.materials.append(m)
        for p in ob.data.polygons: p.material_index = 0
    for o in scene.objects:
        if o.get('grp') == 'glass': o.hide_render = False; o.name = 'nh_glass'
    bpy.ops.object.select_all(action='DESELECT')
    for o in scene.objects:
        if o.type == 'MESH': o.select_set(True)
    out = os.path.join(ROOT, 'assets', 'nighthawks.glb')
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_image_format='JPEG', export_jpeg_quality=88)
    print('EXPORT_OK', out, os.path.getsize(out))
