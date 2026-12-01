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

def figure(name, at, yaw, pose, cloth, skin, hair=None, hat=None, bare_arms=False, cap=None, long=False, woman=False):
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
        capsule(mb, P['neck0'], P['neck1'], 0.048)
        for s in (-1, 1):
            ha = (s * P['haX'], P['ha'][1], P['ha'][2]); ellip(mb, ha, 0.045, 0.055, 0.03)
            if bare_arms:
                sh = (s * 0.2, P['sh'][1], P['sh'][2]); el = (s * P['elX'], P['el'][1], P['el'][2])
                capsule(mb, sh, el, 0.042); capsule(mb, el, ha, 0.036)
    objs = [metaobj(name + '_cloth', cloth_part, cloth, at, yaw), metaobj(name + '_skin', skin_part, skin, at, yaw)]
    hx, hy, hz = P['head']
    def place(o):
        o.parent = None; o.location = Vector(at) + Vector((math.cos(yaw) * o.location.x - math.sin(yaw) * o.location.y, math.sin(yaw) * o.location.x + math.cos(yaw) * o.location.y, o.location.z)); o.rotation_euler = (0, 0, yaw); return o
    # 머리와 얼굴: 호퍼처럼 단순한 면으로. 눈썹 뼈가 눈에 그늘을 드리우고, 코와 턱이 옆모습을 만든다
    def part(tag, x, y, z, sx, sy, sz, m): return place(ball(name + tag, hx + x, hy + y, hz + z, 1.0, m, 'fig', sx, sy, sz))
    part('_head', 0, 0, 0, 0.092, 0.108, 0.122, skin)
    part('_jaw', 0, -0.026, -0.082, 0.060, 0.050, 0.040, skin); part('_chin', 0, -0.064, -0.098, 0.026, 0.018, 0.018, skin)
    part('_nose', 0, -0.108, -0.014, 0.013, 0.022, 0.032, skin); part('_noseT', 0, -0.118, -0.034, 0.016, 0.014, 0.011, skin)
    part('_brow', 0, -0.090, 0.036, 0.064, 0.024, 0.013 if not woman else 0.008, skin)
    for sd in (-1, 1):
        part('_ear%d' % sd, sd * 0.091, 0.008, -0.008, 0.010, 0.020, 0.028, skin)
        part('_eye%d' % sd, sd * 0.034, -0.097, 0.013, 0.015, 0.008, 0.0065, FACE['eye'])
        part('_eb%d' % sd, sd * 0.036, -0.101, 0.045 if not woman else 0.040, 0.022, 0.008, 0.0045, FACE['brow'])
    part('_mouth', 0, -0.094, -0.060, 0.021 if not woman else 0.019, 0.008, 0.0055 if not woman else 0.008, FACE['lipW'] if woman else FACE['lip'])
    if hair:
        place(ball(name + '_hair', hx, hy + 0.022, hz + 0.02, 0.112, hair, 'fig', 0.95, 1.0, 1.0))
        if long:   # 어깨까지 내려오는 머리
            place(ball(name + '_hair2', hx, hy + 0.07, hz - 0.05, 0.118, hair, 'fig', 1.02, 0.75, 1.15)); place(ball(name + '_hair3', hx, hy + 0.095, hz - 0.15, 0.095, hair, 'fig', 1.05, 0.6, 1.0))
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
C = dict(wall='#dcd28c', ceil='#efe9c4', floor='#7f8866', tile='#1c3a30', fascia='#27493c', sill='#2f5a48', cherry='#5a2414', cherryT='#70341f',
         stool='#7a4424', metal='#a9aca0', door='#b9893c', walk='#93a593', curb='#566a5e', road='#465850', brick='#6c2c22', shop='#254438',
         pane='#0d1614', shade='#3a5f47', trim='#4a332a', cup='#e2dfd0', suit='#262d38', suit2='#232a3a', red='#a92e26', white='#aaa697',
         skin='#b9825f', skinW='#cc9c7e', hairR='#9a3f1c', hairB='#b08a4a', hat='#6c6d67', hat2='#3b3c40', sign='#1b3229')
TEXOF = dict(wall='plaster', ceil='plaster', floor='plaster', walk='plaster', road='plaster', tile='green', fascia='green', sill='green', shop='green', sign='green', brick='brick', cherry='wood', cherryT='wood', stool='wood', door='wood')
M = {k: mat(k, v, tex=TEXOF.get(k), tscale=(0.35 if k == 'brick' else 0.5), amount=(0.3 if k == 'brick' else 0.2)) for k, v in C.items()}

# 보도(모퉁이가 둥글다)와 도로
arc = [(-8 + 3 * math.cos(math.pi / 2 + i * math.pi / 24), -0.3 - 3 * math.sin(math.pi / 2 + i * math.pi / 24)) for i in range(13)]
poly('walk', [(30, -3.3)] + arc + [(-11, 10.5), (30, 10.5)], 0, Y0, M['walk'], 'ground')
box('road', -64, 40, -24, 40, -0.3, 0.0, M['road'], 'far')
box('walk_far', -60, 40, 19.5, 34, 0, Y0, M['walk'], 'ground')

# 식당의 윤곽: 긴 앞 유리 → 둥근 모서리 → 비스듬한 뒤 유리 → 뒷벽
cx, cy, R = -4.0, 2.2, 2.2
OUT = [(12, 0), (cx, 0)] + [(cx + R * math.cos(math.radians(90 + i * 7.75)), cy - R * math.sin(math.radians(90 + i * 7.75))) for i in range(1, 21)] + [(0.8, 6.6)]
strip('base', OUT, Y0, 0.95, M['tile'], 'shell', thick=0.22)
strip('sill', OUT, 0.95, 1.0, M['sill'], 'shell', thick=0.30)
strip('fascia', OUT, 2.75, 3.4, M['fascia'], 'shell', thick=0.26)
strip('trim', OUT, 2.71, 2.77, M['sill'], 'shell', thick=0.34)
RING = OUT + [(12, 6.6)]
poly('floor', RING, Y0, Y0 + 0.02, M['floor'], 'interior')
poly('ceil', RING, 2.75, 2.79, M['ceil'], 'interior')
poly('roof', [(p[0], p[1]) for p in RING], 3.38, 3.44, M['fascia'], 'shell')
box('backwall', 0.8, 12.2, 6.6, 6.85, Y0, 2.75, M['wall'], 'interior')
box('endwall', 12.0, 12.2, 0, 6.6, Y0, 3.4, M['wall'], 'interior')
for i, (x, y) in enumerate([(2.75, 0), (7.4, 0), (cx, 0), OUT[-2]]):
    box(f'mull{i}', x - 0.045, x + 0.045, y - 0.045, y + 0.045, 0.95, 2.75, M['fascia'], 'shell')
# 간판: 원작처럼 지붕 위에 따로 선 긴 갈색 판. 어둠에 묻히지 않도록 스스로 조금 밝다.
SIGN = mat('signboard', '#4d3622', emit=0.42); GOLD = mat('gold', '#d0b56c', emit=0.62)
box('sign', -3.9, 9.8, -0.16, -0.08, 3.44, 4.12, SIGN, 'shell')
for (a0, a1, b0, b1) in [(-3.9, 9.8, 3.44, 3.48), (-3.9, 9.8, 4.08, 4.12)]: box('signB', a0, a1, -0.175, -0.16, b0, b1, GOLD, 'shell')
def sign_text(body, x0, width, z, size):
    bpy.ops.object.text_add(location=(x0, -0.165, z), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.data.body = body; o.data.size = size; o.data.extrude = 0.008; o.data.space_character = 1.3
    bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.name = 'signT_' + body[:4]
    if o.dimensions.x > 0: o.scale.x = width / o.dimensions.x
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, GOLD, 'shell')
sign_text('PHILLIES', -2.4, 2.5, 3.60, 0.42)
sign_text('Only 5c', -3.65, 0.8, 3.56, 0.20)
# 카운터(가운데가 빈 긴 고리)와 의자
for i, (x0, x1, y0, y1) in enumerate([(-3.2, 10.4, 1.4, 2.0), (-2.0, 10.4, 4.0, 4.6), (-3.2, -2.6, 2.0, 3.4), (9.8, 10.4, 2.0, 4.0)]):
    box(f'ctr{i}', x0, x1, y0, y1, Y0, 1.08, M['cherry'], 'props', bevel=0.02)
    box(f'ctrT{i}', x0 - 0.07, x1 + 0.07, y0 - 0.07, y1 + 0.07, 1.08, 1.14, M['cherryT'], 'props', bevel=0.02)
poly('ctrDiag', [(-3.2, 3.4), (-2.6, 3.1), (-2.0, 4.0), (-2.0, 4.67)], Y0, 1.14, M['cherry'], 'props')
STOOLS = [(x, 0.85) for x in (-2.9, -1.72, -0.55, 0.6, 1.75, 2.9, 4.05, 5.2, 6.4, 7.6)] + [(x, 5.25) for x in (-1.6, -0.72, 0.17, 1.05, 4.9, 5.9)]
for i, (x, y) in enumerate(STOOLS):
    cyl(f'stoolP{i}', x, y, Y0, Y0 + 0.6, 0.04, M['metal'], 'props', seg=12); cyl(f'stoolS{i}', x, y, Y0 + 0.6, Y0 + 0.68, 0.18, M['stool'], 'props')
# 뒷벽의 커피 통 둘, 받침 선반, 문
box('shelf', 1.35, 2.75, 5.9, 6.55, Y0, 1.1, M['cherry'], 'props', bevel=0.02)
for i, x in enumerate((1.75, 2.36)):
    cyl(f'urn{i}', x, 6.2, 1.1, 1.86, 0.24, M['metal'], 'props'); ball(f'urnT{i}', x, 6.2, 1.86, 0.24, M['metal'], 'props', 1, 1, 0.45); cyl(f'urnK{i}', x, 6.2, 1.96, 2.06, 0.05, M['metal'], 'props', seg=12)
box('door', 2.9, 3.85, 6.56, 6.6, Y0, 2.25, M['door'], 'interior'); box('doorW', 3.2, 3.55, 6.54, 6.57, 1.4, 1.95, M['wall'], 'interior')
for i, (x, y) in enumerate([(-1.5, 1.62), (-0.6, 4.42), (0.28, 4.36), (1.2, 1.7), (-1.5, 4.3)]):
    cyl(f'cup{i}', x, y, 1.14, 1.215, 0.045, M['cup'], 'props', seg=14)
for i, (x, y) in enumerate([(-0.75, 1.7), (2.3, 4.3)]):
    box(f'nap{i}', x - 0.07, x + 0.07, y - 0.05, y + 0.05, 1.14, 1.3, M['metal'], 'props'); cyl(f'salt{i}', x + 0.2, y, 1.14, 1.24, 0.025, M['cup'], 'props', seg=10)

# 길 건너: 아래층은 텅 빈 진열창의 짙은 가게들, 위층은 붉은 벽돌과 초록 차양
PX, PY, ROT = -5.22, 7.45, math.radians(24)        # 정면의 기준점과 방향 (원작의 시선에 수직)
FAC = []
def fb(name, x0, x1, y0, y1, z0, z1, m, grp='far'):
    o = box(name, PX + x0, PX + x1, PY + y0, PY + y1, z0, z1, m, grp); FAC.append(o); return o
fb('shop', -34, 22, 0, 12, Y0, 4.3, M['shop']); fb('brick', -34, 22, 0, 12, 4.3, 10.4, M['brick']); fb('cornice', -34.3, 22.3, -0.3, 12.3, 9.9, 10.4, M['trim'])
fb('shopband', -34, 22, -0.1, 0, 3.62, 3.84, M['sill']); fb('shopcorn', -34.1, 22.1, -0.2, 0, 4.2, 4.45, M['sill'])
fb('walk_far', -34, 22, -1.6, 0, 0, Y0, M['walk'], 'ground')
x = -33.6; i = 0
while x < 21:
    fb(f'win{i}', x, x + 0.85, -0.07, 0, 4.95, 7.4, M['pane']); fb(f'winS{i}', x - 0.12, x + 0.97, -0.14, 0, 4.82, 4.95, M['trim']); fb(f'winH{i}', x - 0.1, x + 0.95, -0.1, 0, 7.4, 7.52, M['trim'])
    if (i * 5 + 1) % 4: fb(f'shd{i}', x, x + 0.85, -0.1, -0.06, 7.4 - 2.45 * [0.3, 0.5, 0.42, 0.62][i % 4], 7.4, M['shade'])
    x += 1.85; i += 1
x = -33.8; i = 0
while x < 20:
    fb(f'pil{i}', x, x + 0.3, -0.1, 0, Y0, 4.2, M['sill']); fb(f'sw{i}', x + 0.5, x + 3.9, -0.07, 0, 0.9, 3.45, M['pane']); fb(f'pil2{i}', x + 4.05, x + 4.3, -0.1, 0, Y0, 4.2, M['sill'])
    fb(f'sd{i}', x + 4.4, x + 5.4, -0.07, 0, 0.3, 3.3, M['pane'])
    if i % 2 == 0: fb(f'disp{i}', x + 0.7, x + 3.0, -0.09, -0.06, 0.95, 1.5, M['stool'])
    x += 5.6; i += 1
for o in FAC:
    lx, ly = o.location.x - PX, o.location.y - PY
    o.location.x = PX + math.cos(ROT) * lx - math.sin(ROT) * ly; o.location.y = PY + math.sin(ROT) * lx + math.cos(ROT) * ly; o.rotation_euler = (0, 0, ROT)
box('dark_r', 16, 60, 9, 40, 0, 13, M['pane'], 'far')

# 인물 넷
FACE = dict(eye=mat('f_eye', '#2a1d18', vary=0.0), brow=mat('f_brow', '#3a2a20', vary=0.0), lip=mat('f_lip', '#8a5142', vary=0.0), lipW=mat('f_lipW', '#a82a26', vary=0.0))
sys.path.insert(0, HERE)
import mpfb_fig
SEAT = Y0 + 0.68
HAIRD = mat('hairD', '#2b211b', vary=0.05); SHOE = mat('shoe', '#17130f', vary=0.0)
SHIRT = mat('shirt', '#b9b7ad', vary=0.03)
def fm(cloth, skin, hair, lip, legs=None): return dict(cloth=cloth, legs=legs or cloth, skin=skin, hair=hair, lip=lip, eye=FACE['eye'], shoe=SHOE)
def fedora(name, f, m):
    parts = [cyl(name + '_hatc', 0, 0, 0.0, 0.125, 0.104, m, 'fig', r2=0.092), cyl(name + '_hatb', 0, 0, -0.012, 0.004, 0.185, m, 'fig'), cyl(name + '_hatr', 0, 0, 0.0, 0.03, 0.107, HAIRD, 'fig')]
    mpfb_fig.place(parts, f['crown'] + f['up'] * -0.055, f['up']); mpfb_fig.attach(f, parts, 'head')
def collar(name, f, m):                                     # 셔츠 깃: 목과 옷의 경계를 덮는 띠
    parts = [cyl(name + '_collar', 0, 0, -0.012, 0.040, 0.071, m, 'fig', r2=0.062)]
    mpfb_fig.place(parts, f['neck'], f['neckdir']); mpfb_fig.attach(f, parts, 'neck01')
f1 = mpfb_fig.human('man', (-1.72, 0.85), math.pi, 'hunch', fm(M['suit'], M['skin'], HAIRD, FACE['lip']), dict(age=0.6, weight=0.55), seat=SEAT, cloth_push=0.02, collar=True)
fedora('man', f1, M['hat']); collar('man', f1, SHIRT)
f2 = mpfb_fig.human('gent', (-0.72, 5.25), math.radians(14), 'sit', fm(M['suit2'], M['skin'], HAIRD, FACE['lip']), dict(age=0.58, weight=0.5), seat=SEAT, cloth_push=0.02, collar=True)
fedora('gent', f2, M['hat']); collar('gent', f2, SHIRT)
f3 = mpfb_fig.human('lady', (0.17, 5.25), math.radians(-6), 'lady', fm(M['red'], M['skinW'], M['hairR'], FACE['lipW']), dict(gender=0.0, age=0.42, weight=0.42, cupsize=0.45), seat=SEAT, sleeves='short', cloth_push=0.016, hair_push=0.028)
hb = []
for k, (du, db, r) in enumerate([(-0.15, 0.035, 0.092), (-0.25, 0.045, 0.085)]):      # 어깨까지 내려오는 뒷머리
    c = f3['scalp'] + f3['up'] * du - f3['front'] * db; hb.append(ball('lady_hairL%d' % k, c.x, c.y, c.z, r, M['hairR'], 'fig', 1.1, 0.75, 1.15))
mpfb_fig.attach(f3, hb, 'head')
f4 = mpfb_fig.human('cook', (1.51, 3.05), math.radians(-75), 'bend', fm(M['white'], M['skin'], M['hairB'], FACE['lip']), dict(age=0.8, weight=0.45), floor=Y0, cloth_push=0.022, collar=True)
collar('cook', f4, M['white'])
cap = [cyl('cook_cap', 0, 0, 0.0, 0.11, 0.098, M['white'], 'fig', r2=0.104)]; mpfb_fig.place(cap, f4['crown'] + f4['up'] * -0.05, f4['up']); mpfb_fig.attach(f4, cap, 'head')

# 유리 (굽지 않는다 — 앱에서 따로 그린다)
GL = bpy.data.materials.new('glass'); GL.use_nodes = True
strip('glass', OUT, 1.0, 2.75, GL, 'glass')

# 실내의 형광등: 천장 아래에 숨은 길쭉한 면광원
def area(name, x, y, sx, sy, watts):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = watts; L.color = (1.0, 0.95, 0.70)
    o = bpy.data.objects.new(name, L); col.objects.link(o); o.location = (x, y, 2.69); return o
area('L1', 1.0, 3.2, 6.5, 2.2, 470); area('L2', 7.5, 3.2, 5.0, 2.2, 360); area('L0', -3.6, 2.4, 1.8, 1.8, 115)
SL = bpy.data.lights.new('street', 'AREA'); SL.size = 8; SL.energy = 900; SL.color = (0.78, 0.90, 0.84)
so = bpy.data.objects.new('street', SL); col.objects.link(so); so.location = (-12, -3, 9); so.rotation_euler = (math.radians(62), 0, math.radians(-8))
SL2 = bpy.data.lights.new('street2', 'AREA'); SL2.size = 8; SL2.energy = 700; SL2.color = (0.78, 0.90, 0.84)
so2 = bpy.data.objects.new('street2', SL2); col.objects.link(so2); so2.location = (-9, 2, 9); so2.rotation_euler = (math.radians(62), 0, math.radians(82))
SL3 = bpy.data.lights.new('street3', 'AREA'); SL3.size = 10; SL3.energy = 1100; SL3.color = (0.78, 0.90, 0.84)   # 앞쪽 포장을 옅게 밝히는 가로등
so3 = bpy.data.objects.new('street3', SL3); col.objects.link(so3); so3.location = (-3, -9, 10)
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

if MODE in ('preview', 'face'):
    GL.node_tree.nodes.clear()                       # 미리보기에서는 유리를 뺀다(빛 계산을 가리지 않게)
    for o in scene.objects:
        if o.get('grp') == 'glass': o.hide_render = True
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); col.objects.link(co); scene.camera = co
    co.location = (3.12, -11.29, 1.62); tgt = Vector((-1.76, -0.32, 2.08)); co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
    cam.sensor_fit = 'VERTICAL'; cam.angle_y = math.radians(30.5)
    if MODE == 'face':
        co.location = (0.9, 2.6, 1.72); tgt = Vector((0.2, 5.1, 1.62)); co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.angle_y = math.radians(34); scene.cycles.samples = 48
    scene.render.resolution_x = 1280 if MODE == 'preview' else 900; scene.render.resolution_y = 700 if MODE == 'preview' else 500
    out = os.path.join(ROOT, '_local', 'test', 'blender_%s.png' % MODE); scene.render.filepath = out; scene.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('PREVIEW_OK', out)

# ---------------------------------------------------------------- 굽기와 내보내기
if MODE == 'bake':
    for o in scene.objects:
        if o.get('grp') == 'glass': o.hide_render = True
    SIZES = dict(ground=2048, shell=2048, interior=2048, props=2048, far=2048, fig=2048)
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
    # 인물: 뼈대를 살린 채로 굽는다. 인물마다 그림판의 1/4씩 (몸과 얼굴은 서로 다른 그림판)
    figs = [o for o in scene.objects if o.type == 'MESH' and o.get('grp') == 'figs']
    if figs:
        imgB = bpy.data.images.new('nh_figs', 2048, 2048, alpha=False); imgF = bpy.data.images.new('nh_faces', 2048, 2048, alpha=False)
        for k, ob in enumerate(figs):
            isF = [bool(sl.material.get('atlas') == 'face') for sl in ob.material_slots]
            for want in (False, True):
                bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
                for p in ob.data.polygons: p.select = (isF[p.material_index] == want)
                bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006); bpy.ops.object.mode_set(mode='OBJECT')
            uv = ob.data.uv_layers.active.data; ox, oy = (k % 2) * 0.5 + 0.005, (k // 2) * 0.5 + 0.005
            for d in uv: d.uv = (ox + d.uv[0] * 0.49, oy + d.uv[1] * 0.49)
        for k, ob in enumerate(figs):
            for sl in ob.material_slots:
                nt = sl.material.node_tree; n = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'
                n.image = imgF if sl.material.get('atlas') == 'face' else imgB
                for x in nt.nodes: x.select = False
                n.select = True; nt.nodes.active = n
            bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
            bpy.ops.object.bake(type='COMBINED', margin=6, use_clear=False); print('BAKED', ob.name, len(ob.data.polygons), 'faces')
        mB = bpy.data.materials.new('nh_figs_m'); mF = bpy.data.materials.new('nh_faces_m')
        for m, img in ((mB, imgB), (mF, imgF)):
            m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); it = nt.nodes.new('ShaderNodeTexImage'); it.image = img; nt.links.new(it.outputs['Color'], b.inputs['Base Color'])
            path = os.path.join(ROOT, '_local', 'test', 'bake_%s.png' % img.name); img.filepath_raw = path; img.file_format = 'PNG'; img.save()
        for ob in figs:
            isF = [bool(sl.material.get('atlas') == 'face') for sl in ob.material_slots]
            idx = [1 if isF[p.material_index] else 0 for p in ob.data.polygons]
            ob.data.materials.clear(); ob.data.materials.append(mB); ob.data.materials.append(mF)
            for p, i in zip(ob.data.polygons, idx): p.material_index = i
            ob.name = 'nhf_' + ob.name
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
        if o.type in ('MESH', 'ARMATURE'): o.select_set(True)
    out = os.path.join(ROOT, 'assets', 'nighthawks.glb')
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_image_format='JPEG', export_jpeg_quality=88, export_rest_position_armature=False, export_animations=False, export_skins=True)
    print('EXPORT_OK', out, os.path.getsize(out))
