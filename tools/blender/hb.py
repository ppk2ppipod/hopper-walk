# 호퍼 장면 공용 도구 — 재질 · 형태 · 인물 · 조명 · 굽기 · GLB 내보내기
# 장면 스크립트에서:  from hb import *  …  finish_scene('이름', cam, tgt, fov)
# 실행:  blender -b -P tools/blender/scenes/<장면>.py -- preview | bake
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


# ---------------------------------------------------------------- 공용 재질(붓 자국)과 인물
sys.path.insert(0, HERE)
import mpfb_fig
def M_(colors, texof=None, **kw):
    """색 이름표 → 재질 묶음. texof: 이름 → 'plaster'|'wood'|'brick'|'green' (ComfyUI로 그린 붓 자국)"""
    texof = texof or {}
    return {k: mat(k, v, tex=texof.get(k), tscale=(0.35 if texof.get(k) == 'brick' else 0.5), amount=(0.3 if texof.get(k) == 'brick' else 0.2)) for k, v in colors.items()}
FACE = dict(eye=mat('f_eye', '#2a1d18', vary=0.0), brow=mat('f_brow', '#3a2a20', vary=0.0), lip=mat('f_lip', '#8a5142', vary=0.0), lipW=mat('f_lipW', '#a82a26', vary=0.0))
SHOE = mat('shoe', '#17130f', vary=0.0); HAIRD = mat('hairD', '#2b211b', vary=0.05); SHIRT = mat('shirt', '#b9b7ad', vary=0.03)
SKIN = mat('skin', '#b9825f'); SKINW = mat('skinW', '#cc9c7e')
def fm(cloth, skin=None, hair=None, lip=None, legs=None):
    return dict(cloth=cloth, legs=legs or cloth, skin=skin or SKIN, hair=hair or HAIRD, lip=lip or FACE['lip'], eye=FACE['eye'], shoe=SHOE)
def human(name, at, yaw, pose, mats, macro=None, **kw): return mpfb_fig.human(name, at, yaw, pose, mats, macro or {}, **kw)
def fedora(name, f, m, band=None):
    parts = [cyl(name + '_hatc', 0, 0, 0.0, 0.125, 0.104, m, 'fig', r2=0.092), cyl(name + '_hatb', 0, 0, -0.012, 0.004, 0.185, m, 'fig'), cyl(name + '_hatr', 0, 0, 0.0, 0.03, 0.107, band or HAIRD, 'fig')]
    mpfb_fig.place(parts, f['crown'] + f['up'] * -0.055, f['up']); mpfb_fig.attach(f, parts, 'head')
def cloche(name, f, m):                                      # 1920년대 여성의 종 모양 모자
    parts = [ball(name + '_clo', 0, 0, 0.0, 1.0, m, 'fig', 0.112, 0.122, 0.115), cyl(name + '_clob', 0, 0, -0.06, -0.035, 0.135, m, 'fig', r2=0.118)]
    mpfb_fig.place(parts, f['crown'] + f['up'] * -0.062 - f['front'] * 0.012, f['up']); mpfb_fig.attach(f, parts, 'head')
def cloche_low(name, f, m, brow=0.10, r=0.114, flare=0.130):
    """눈썹까지 푹 눌러쓴 클로슈: 머리에 꼭 맞는 종 모양 몸통을 눈썹 높이에서 자르고, 그 아래로 짧은 챙이 밖으로 벌어지며 내려와 눈가에 그늘을 드리운다.
    brow: 정수리에서 챙 아래 끝까지(m)."""
    c0 = brow - 0.032                                                   # 몸통 중심: 정수리에서 이만큼 아래
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=18, radius=1.0, location=(0, 0, 0))
    o = bpy.context.object; o.name = name + '_clo'; o.scale = (r, r * 1.06, r * 0.95); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context='VERTS'); bm.to_mesh(o.data); bm.free()
    finish(o, m, 'fig', True)
    s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = 0.006
    brim = cyl(name + '_clob', 0, 0, -0.032, 0.0, flare, m, 'fig', seg=32, r2=r * 1.0)     # 위는 몸통에 붙고 아래로 벌어진다
    parts = [o, brim]; mpfb_fig.place(parts, f['crown'] + f['up'] * -c0 - f['front'] * 0.006, f['up']); mpfb_fig.attach(f, parts, 'head')
def cap(name, f, m, h=0.11):
    parts = [cyl(name + '_cap', 0, 0, 0.0, h, 0.098, m, 'fig', r2=0.104)]; mpfb_fig.place(parts, f['crown'] + f['up'] * -0.05, f['up']); mpfb_fig.attach(f, parts, 'head')
def collar(name, f, m=None):                                 # 셔츠 깃: 목과 옷의 경계를 덮는 띠
    parts = [cyl(name + '_collar', 0, 0, -0.012, 0.040, 0.071, m or SHIRT, 'fig', r2=0.062)]
    mpfb_fig.place(parts, f['neck'], f['neckdir']); mpfb_fig.attach(f, parts, 'neck01')
def long_hair(name, f, m, parts=((-0.15, 0.035, 0.092), (-0.25, 0.045, 0.085))):       # 어깨까지 내려오는 뒷머리
    hb_ = []
    for k, (du, db, r) in enumerate(parts):
        c = f['scalp'] + f['up'] * du - f['front'] * db; hb_.append(ball('%s_hairL%d' % (name, k), c.x, c.y, c.z, r, m, 'fig', 1.1, 0.75, 1.15))
    mpfb_fig.attach(f, hb_, 'head')
def bun(name, f, m):                                         # 올린 머리
    c = f['scalp'] - f['front'] * 0.07 + f['up'] * 0.0; mpfb_fig.attach(f, [ball(name + '_bun', c.x, c.y, c.z, 0.06, m, 'fig', 1.1, 1.0, 0.9)], 'head')

# ---------------------------------------------------------------- 앱 좌표로 적기 (x, 높이, z — 앱의 z는 Blender의 -y)
def B(name, x0, x1, ylo, yhi, z0, z1, m, grp, **kw): return box(name, x0, x1, -z1, -z0, ylo, yhi, m, grp, **kw)
def CY(name, x, ybase, z, r, h, m, grp, **kw): return cyl(name, x, -z, ybase, ybase + h, r, m, grp, **kw)
def BL(name, x, y, z, r, m, grp, sx=1, sy=1, sz=1): return ball(name, x, -z, y, r, m, grp, sx, sz, sy)
def wins(name, axis, face, x0, x1, ybase, n, w, h, pane, trim, grp='far', lit=None, depth=0.06):
    """벽면에 창을 n개 고르게 낸다. axis 'x': z=face 인 면을 따라 x0~x1, axis 'z': x=face 인 면을 따라 z0~z1. lit(i) → 재질 또는 None"""
    step = (x1 - x0) / n
    for i in range(n):
        c = x0 + step * (i + 0.5); m = (lit(i) if lit else None) or pane
        if axis == 'x':
            B(f'{name}{i}', c - w / 2, c + w / 2, ybase, ybase + h, face, face + depth, m, grp); B(f'{name}s{i}', c - w / 2 - 0.12, c + w / 2 + 0.12, ybase - 0.14, ybase, face, face + depth * 2, trim, grp)
        else:
            B(f'{name}{i}', face, face + depth, ybase, ybase + h, c - w / 2, c + w / 2, m, grp); B(f'{name}s{i}', face, face + depth * 2, ybase - 0.14, ybase, c - w / 2 - 0.12, c + w / 2 + 0.12, trim, grp)

def Q(name, pts, m, grp, thick=0.0):
    """앱 좌표의 점들(x, 높이, z)로 면 하나를 만든다 (지붕·차양 같은 비스듬한 면)."""
    bm = bmesh.new(); vs = [bm.verts.new((p[0], -p[2], p[1])) for p in pts]; bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); col.objects.link(o)
    if thick > 0:
        sd = o.modifiers.new('sol', 'SOLIDIFY'); sd.thickness = thick; sd.offset = 0.0
    return finish(o, m, grp)
def TREE(name, x, z, r, h, m, trunk=None, grp='far', kind='round'):
    """어두운 덩어리로 본 나무. kind 'round'(활엽수) | 'cone'(침엽수)"""
    if trunk: cyl(name + 't', x, -z, 0, h * 0.45, r * 0.09, trunk, grp, seg=8)
    if kind == 'cone': return cyl(name + 'c', x, -z, h * 0.2, h, r, m, grp, seg=10, r2=0.02)
    ball(name + 'a', x, -z, h * 0.62, r, m, grp, 1, 1, 1.15); return ball(name + 'b', x + r * 0.35, -z + r * 0.2, h * 0.5, r * 0.75, m, grp, 1, 1, 1.0)
def gable(name, x0, x1, z0, z1, ybase, rise, m_roofA, m_roofB, m_wall, grp='shell', over=0.4, ridge='x'):
    """맞배지붕. ridge 'x': 용마루가 x방향 (박공이 x0·x1 쪽), 'z': 용마루가 z방향"""
    if ridge == 'x':
        zc = (z0 + z1) / 2
        Q(name + 'A', [(x0 - over, ybase, z1 + over), (x1 + over, ybase, z1 + over), (x1 + over, ybase + rise, zc), (x0 - over, ybase + rise, zc)], m_roofA, grp, 0.08)
        Q(name + 'B', [(x0 - over, ybase, z0 - over), (x1 + over, ybase, z0 - over), (x1 + over, ybase + rise, zc), (x0 - over, ybase + rise, zc)], m_roofB, grp, 0.08)
        for i, x in enumerate((x0, x1)): Q(name + f'G{i}', [(x, ybase, z0), (x, ybase, z1), (x, ybase + rise * 0.94, zc)], m_wall, grp)
    else:
        xc = (x0 + x1) / 2
        Q(name + 'A', [(x1 + over, ybase, z0 - over), (x1 + over, ybase, z1 + over), (xc, ybase + rise, z1 + over), (xc, ybase + rise, z0 - over)], m_roofA, grp, 0.08)
        Q(name + 'B', [(x0 - over, ybase, z0 - over), (x0 - over, ybase, z1 + over), (xc, ybase + rise, z1 + over), (xc, ybase + rise, z0 - over)], m_roofB, grp, 0.08)
        for i, z in enumerate((z0, z1)): Q(name + f'G{i}', [(x0, ybase, z), (x1, ybase, z), (xc, ybase + rise * 0.94, z)], m_wall, grp)

def block(name, x0, x1, z0, z1, h, m, faces, pane, trim, grp='far', y0=1.3, fh=3.3, bay=2.7, ww=1.15, wh=1.8, shade=None, lit=None, cornice=None):
    """창이 줄지어 난 건물 한 채. faces: 'z+ z- x+ x-' 중 창을 낼 면.  shade(i, 층) → (재질, 내린 비율) | None,  lit(i, 층) → 재질 | None"""
    B(name, x0, x1, 0, h, z0, z1, m, grp)
    if cornice: B(name + 'c', x0 - 0.25, x1 + 0.25, h - 0.45, h, z0 - 0.25, z1 + 0.25, cornice, grp)
    floors = max(1, int((h - y0 - 0.6) / fh))
    for f in faces.split():
        for fl in range(floors):
            y = y0 + fl * fh
            a0, a1 = (x0 + 0.5, x1 - 0.5) if f[0] == 'z' else (z0 + 0.5, z1 - 0.5)
            n = max(1, round((a1 - a0) / bay)); step = (a1 - a0) / n; d = 0.06
            for i in range(n):
                c = a0 + step * (i + 0.5); pm = (lit(i, fl) if lit else None) or pane; sh = shade(i, fl) if shade else None; tag = f'{name}{f}{fl}_{i}'
                if f == 'z+': fa, fb = z1, z1 + d
                elif f == 'z-': fa, fb = z0 - d, z0
                elif f == 'x+': fa, fb = x1, x1 + d
                else: fa, fb = x0 - d, x0
                def put(nm, lo, hi, ya, yb, mm, extra=0.0):
                    if f[0] == 'z': B(nm, lo, hi, ya, yb, fa - (extra if f == 'z-' else 0), fb + (extra if f == 'z+' else 0), mm, grp)
                    else: B(nm, fa - (extra if f == 'x-' else 0), fb + (extra if f == 'x+' else 0), ya, yb, lo, hi, mm, grp)
                put(tag, c - ww / 2, c + ww / 2, y, y + wh, pm); put(tag + 's', c - ww / 2 - 0.12, c + ww / 2 + 0.12, y - 0.14, y, trim, 0.06); put(tag + 'h', c - ww / 2 - 0.08, c + ww / 2 + 0.08, y + wh, y + wh + 0.12, trim, 0.03)
                if sh: put(tag + 'd', c - ww / 2, c + ww / 2, y + wh * (1 - sh[1]), y + wh, sh[0], 0.02)

def chair(name, x, z, deg, m, grp='props', seat=0.45, back=0.95):
    """앱 좌표 (x, z)에 의자를 놓는다. deg=0 이면 앉은 사람이 +z(보는 사람 쪽)를 본다."""
    y = -z
    o = [box(name + 's', x - 0.21, x + 0.21, y - 0.21, y + 0.21, seat - 0.02, seat + 0.02, m, grp, bevel=0.01)]
    for sx in (-1, 1):
        o.append(box(name + f'lf{sx}', x + sx * 0.19 - 0.02, x + sx * 0.19 + 0.02, y - 0.21, y - 0.17, 0, seat - 0.02, m, grp))
        o.append(box(name + f'lb{sx}', x + sx * 0.19 - 0.02, x + sx * 0.19 + 0.02, y + 0.17, y + 0.21, 0, back, m, grp))
    o.append(box(name + 'b1', x - 0.21, x + 0.21, y + 0.18, y + 0.21, back - 0.15, back, m, grp, bevel=0.008)); o.append(box(name + 'b2', x - 0.19, x + 0.19, y + 0.185, y + 0.205, back - 0.35, back - 0.28, m, grp))
    rot_z(o, (x, y), deg)

# ---------------------------------------------------------------- 조명과 하늘
def area(name, x, y, z, sx, sy, watts, color=(1.0, 0.95, 0.70), rot=None):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = watts; L.color = color
    o = bpy.data.objects.new(name, L); col.objects.link(o); o.location = (x, y, z)
    if rot: o.rotation_euler = [math.radians(a) for a in rot]
    return o
def point(name, x, y, z, watts, color=(1.0, 0.9, 0.7), r=0.1):
    L = bpy.data.lights.new(name, 'POINT'); L.energy = watts; L.color = color; L.shadow_soft_size = r
    o = bpy.data.objects.new(name, L); col.objects.link(o); o.location = (x, y, z); return o
def sun(name, direction, strength, color=(1.0, 0.95, 0.85), angle=3.0):
    """direction: 빛이 날아가는 방향(해에서 땅으로)."""
    L = bpy.data.lights.new(name, 'SUN'); L.energy = strength; L.color = color; L.angle = math.radians(angle)
    o = bpy.data.objects.new(name, L); col.objects.link(o); o.rotation_euler = Vector(direction).normalized().to_track_quat('-Z', 'Y').to_euler(); return o
def world(color, strength=1.0):
    W = bpy.data.worlds.new('world'); W.use_nodes = True; scene.world = W
    bg = W.node_tree.nodes.get('Background'); bg.inputs[0].default_value = tuple(color) + (1,); bg.inputs[1].default_value = strength
def text3d(name, body, at, width, size, m, grp, rot=(90, 0, 0), extrude=0.008):
    bpy.ops.object.text_add(location=at, rotation=[math.radians(a) for a in rot])
    o = bpy.context.object; o.data.body = body; o.data.size = size; o.data.extrude = extrude; o.data.space_character = 1.3
    bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.name = name
    if o.dimensions.x > 0: o.scale.x = width / o.dimensions.x
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, grp)
def glass(name, pts, z0, z1):
    """굽지 않는 유리 면 (앱에서 따로 그린다)."""
    GL = bpy.data.materials.get('glass') or bpy.data.materials.new('glass'); GL.use_nodes = True
    return strip(name, pts, z0, z1, GL, 'glass')
def rot_z(objs, pivot, deg):
    """상자들을 한 점을 축으로 돌려 놓는다 (비스듬한 건물 등)."""
    a = math.radians(deg); px, py = pivot
    for o in objs:
        lx, ly = o.location.x - px, o.location.y - py
        o.location.x = px + math.cos(a) * lx - math.sin(a) * ly; o.location.y = py + math.sin(a) * lx + math.cos(a) * ly; o.rotation_euler = (0, 0, a)

# ---------------------------------------------------------------- 렌더 · 굽기 · 내보내기
def finish_scene(name, cam, tgt, fov, sizes=None, close=None, exposure=0.0):
    """cam/tgt/fov: 원작 시점(확인 렌더용).  close: (cam, tgt, fov) 인물 근접 확인용 ('face' 모드)."""
    scene.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'METAL'; prefs.get_devices()
        for d in prefs.devices: d.use = True
        scene.cycles.device = 'GPU'
    except Exception as e:
        print('GPU 설정 실패, CPU로 진행:', e)
    scene.cycles.samples = 64 if MODE != 'bake' else 144
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'Standard'; scene.view_settings.exposure = exposure
    if MODE in ('preview', 'face'):
        for o in scene.objects:
            if o.get('grp') == 'glass': o.hide_render = True
        c = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', c); col.objects.link(co); scene.camera = co
        if MODE == 'face' and close: cam, tgt, fov = close
        co.location = cam; co.rotation_euler = (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler()
        c.sensor_fit = 'VERTICAL'; c.angle_y = math.radians(fov)
        scene.render.resolution_x = 960; scene.render.resolution_y = 525
        out = os.path.join(ROOT, '_local', 'test', '%s_%s.png' % (name, MODE)); scene.render.filepath = out; scene.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
        print('PREVIEW_OK', out)
        return
    if MODE != 'bake': return
    for o in scene.objects:
        if o.get('grp') == 'glass': o.hide_render = True
    SIZES = dict(ground=2048, shell=2048, interior=2048, props=2048, far=2048, fig=1024); SIZES.update(sizes or {})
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
        path = os.path.join(ROOT, '_local', 'test', 'bake_%s_%s.png' % (name, grp)); img.filepath_raw = path; img.file_format = 'PNG'; img.save()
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
            path = os.path.join(ROOT, '_local', 'test', 'bake_%s_%s.png' % (name, img.name)); img.filepath_raw = path; img.file_format = 'PNG'; img.save()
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
    out = os.path.join(ROOT, 'assets', name + '.glb')
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_image_format='JPEG', export_jpeg_quality=88, export_rest_position_armature=False, export_animations=False, export_skins=True)
    print('EXPORT_OK', out, os.path.getsize(out))

