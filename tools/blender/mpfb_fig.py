# MPFB(MakeHuman)로 사람을 만들고, 자세를 잡고, 옷·살·머리칼을 색면으로 나눈다.
# 호퍼의 인물처럼 단순한 색면이되, 얼굴과 손은 실제 사람의 비례를 갖는다.
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion
from bl_ext.blender_org.mpfb.services.humanservice import HumanService

SKIN_BONES = ('head', 'jaw', 'special', 'oris', 'tongue', 'levator', 'eye.', 'orbicularis', 'temporalis', 'oculi', 'risorius', 'neck')
HAND_BONES = ('wrist', 'finger', 'metacarpal')
FOOT_BONES = ('foot', 'toe')

def _aim(rig, name, d):
    """뼈가 가리키는 방향(뼈대 공간)을 d로 돌린다."""
    pb = rig.pose.bones[name]; bpy.context.view_layer.update()
    M = pb.matrix.copy(); cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    q = cur.rotation_difference(Vector(d).normalized())
    pb.matrix = Matrix.Translation(M.to_translation()) @ q.to_matrix().to_4x4() @ M.to_3x3().to_4x4()
    bpy.context.view_layer.update()

def _lean(a):
    a = math.radians(a); return (0, -math.sin(a), math.cos(a))

POSES = {
    # 카운터에 팔을 얹고 앉은 손님
    'sit': dict(spine=(4, 9, 14, 18, 20), neck=(16, 12, 8), thigh=(0.10, -1, -0.10), shin=(0.0, 0.16, -1),
                armL=((0.30, -0.78, -0.54), (-0.36, -0.92, -0.06)), armR=((-0.30, -0.78, -0.54), (0.36, -0.92, -0.06))),
    # 더 웅크린 손님 (등을 보이는 남자)
    'hunch': dict(spine=(6, 14, 22, 28, 30), neck=(30, 26, 22), thigh=(0.10, -1, -0.10), shin=(0.0, 0.16, -1),
                  armL=((0.26, -0.78, -0.56), (-0.36, -0.92, -0.04)), armR=((-0.26, -0.78, -0.56), (0.36, -0.92, -0.04))),
    # 한 손을 얼굴 가까이 든 여자
    'lady': dict(spine=(3, 8, 12, 15, 16), neck=(14, 12, 10), thigh=(0.06, -1, -0.10), shin=(0.0, 0.16, -1),
                 armL=((0.28, -0.78, -0.54), (-0.36, -0.92, -0.06)), armR=((-0.14, -0.72, -0.68), (0.30, -0.30, 0.90))),
    # 카운터 아래로 몸을 숙인 점원
    'bend': dict(spine=(14, 24, 32, 38, 42), neck=(26, 12, 0), thigh=None, shin=None,
                 armL=((0.10, -0.42, -0.90), (-0.06, -0.62, -0.78)), armR=((-0.10, -0.42, -0.90), (0.06, -0.62, -0.78))),
}

def human(name, at, yaw, pose, mats, macro, seat=None, floor=0.0, sleeves='long', hair_helper=False, cloth_push=0.016, hair_push=0.006):
    """mats: dict(cloth, skin, hair, lip, eye, shoe[, legs]).  반환: (몸 객체, 얼굴 객체, 머리 정보)"""
    md = dict(gender=1.0, age=0.5, muscle=0.5, weight=0.5, proportions=0.5, height=0.5, cupsize=0.5, firmness=0.5,
              race=dict(asian=0.0, caucasian=1.0, african=0.0)); md.update(macro)
    base = HumanService.create_human(mask_helpers=False, scale=0.1, macro_detail_dict=md)
    rig = HumanService.add_builtin_rig(base, 'default')
    P = POSES[pose]
    bpy.context.view_layer.update()
    ev = base.evaluated_get(bpy.context.evaluated_depsgraph_get())
    REST = [v.co.copy() for v in ev.data.vertices]                     # 자세를 잡기 전의 좌표: 옷의 경계를 곧게 자르는 데 쓴다
    BL = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
    bpy.context.view_layer.objects.active = rig
    curl = P.get('curl', 24)
    for s_ in ('L', 'R'):
        for f in range(2, 6):
            tipb = rig.pose.bones.get('finger%d-3.%s' % (f, s_))
            if not tipb: continue
            chain = [rig.pose.bones['finger%d-%d.%s' % (f, j, s_)] for j in (1, 2, 3)]
            best = None
            for sign in (1, -1):
                for pb in chain: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(sign * curl))
                bpy.context.view_layer.update(); z = tipb.tail.z
                if best is None or z < best[0]: best = (z, sign)
            for pb in chain: pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(best[1] * curl))
    bpy.context.view_layer.update()
    for b, a in zip(('spine05', 'spine04', 'spine03', 'spine02', 'spine01'), P['spine']): _aim(rig, b, _lean(a))
    for b, a in zip(('neck01', 'neck02', 'neck03'), P['neck']): _aim(rig, b, _lean(a))
    for s, sx in (('L', 1), ('R', -1)):
        if P['thigh']:
            t = P['thigh']; _aim(rig, 'upperleg01.' + s, (sx * t[0], t[1], t[2]))
            t = P['shin']; _aim(rig, 'lowerleg01.' + s, (sx * t[0], t[1], t[2]))
        up, lo = P['arm' + s]; _aim(rig, 'upperarm01.' + s, up); _aim(rig, 'lowerarm01.' + s, lo)
    # 고개: 목보다 조금 더 숙인다
    pb = rig.pose.bones['head']; bpy.context.view_layer.update(); M = pb.matrix.copy()
    pb.matrix = Matrix.Translation(M.to_translation()) @ Matrix.Rotation(math.radians(P.get('head', 14)), 4, 'X') @ M.to_3x3().to_4x4()
    bpy.context.view_layer.update()
    pn = rig.pose.bones['neck01']; nhead = pn.head.copy(); ndir = (pn.tail - pn.head).normalized()
    hup = (pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, 1))).normalized(); hjoint = pb.head.copy()
    hip = (rig.matrix_world @ rig.pose.bones['spine05'].head).copy()
    # 자세를 메시에 굳힌다
    bpy.ops.object.select_all(action='DESELECT'); base.select_set(True); bpy.context.view_layer.objects.active = base
    bpy.ops.object.convert(target='MESH')
    me = base.data
    gname = {g.index: g.name for g in base.vertex_groups}
    bones = set(b.name for b in rig.data.bones)
    region = []; keep = []; tags = []
    for v in me.vertices:
        names = {gname[g.group]: g.weight for g in v.groups}
        is_eye = 'helper-l-eye' in names or 'helper-r-eye' in names
        is_hair = hair_helper and 'helper-hair' in names
        keep.append('body' in names or is_eye or is_hair)
        best = max(((w, n) for n, w in names.items() if n in bones), default=(0, ''))[1]
        if is_eye: r = 'eye'
        elif is_hair: r = 'hair'
        elif best.startswith('neck01') and 'collar' in mats: r = 'collar'
        elif best.startswith(SKIN_BONES): r = 'head'
        elif best.startswith(HAND_BONES): r = 'skin'
        elif best.startswith(FOOT_BONES): r = 'shoe'
        elif best.startswith('lowerarm') or best.startswith('upperarm02'): r = 'skin' if sleeves == 'short' else 'cloth'
        elif best.startswith('lowerleg'): r = 'skin' if sleeves == 'short' else 'legs'
        elif best.startswith('upperleg'): r = 'cloth' if sleeves == 'short' else 'legs'
        else: r = 'cloth'
        if r == 'head' and 'lips' in names and names['lips'] > 0.5: r = 'lip'
        if r == 'head' and 'scalp' in names and names['scalp'] > 0.5 and not hair_helper: r = 'hairS'
        region.append(r)
    # 옷과 살의 경계를 매끈하게: 이웃의 다수결로 몇 번 고른다
    nb = [[] for _ in me.vertices]
    for e in me.edges: a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    soft = ('cloth', 'legs', 'skin', 'head', 'shoe', 'collar')
    for _ in range(4):
        new = list(region)
        for i, r in enumerate(region):
            if r not in soft or not keep[i]: continue
            c = {}
            for j in nb[i]:
                rj = region[j]; rj = 'head' if rj in ('lip', 'hairS') else rj
                if rj in soft: c[rj] = c.get(rj, 0) + 1
            if c:
                m, n = max(c.items(), key=lambda kv: kv[1])
                if m != r and n * 2 > sum(c.values()): new[i] = m
        region = new
    # 옷깃·소매·바짓단: 뼈에 수직인 평면으로 곧게 자른다 (가중치 경계의 톱니를 없앤다)
    def along(i, a, b): d = (b - a).normalized(); return (REST[i] - a).dot(d)
    dom = []
    for v in me.vertices:
        names = {gname[g.group]: g.weight for g in v.groups}
        dom.append(max(((w, n) for n, w in names.items() if n in bones), default=(0, ''))[1])
    n0, n1 = BL['neck01'][0], BL['neck02'][0]
    for i, r in enumerate(region):
        if not keep[i] or r in ('eye', 'hair', 'lip', 'hairS'): continue
        b = dom[i]
        if b.startswith(('neck', 'spine01', 'spine02', 'clavicle', 'head', 'jaw')) and r in soft:
            t = along(i, n0, n1); rad = ((REST[i] - n0) - (n1 - n0).normalized() * t).length
            if rad < 0.10 and t > -0.06:
                if 'collar' in mats: region[i] = 'cloth' if t < 0.012 else 'head'
                else: region[i] = 'cloth' if t < -0.035 else 'head'
        for s_ in ('L', 'R'):
            if not b.endswith('.' + s_): continue
            if b.startswith(('lowerarm', 'wrist', 'finger', 'metacarpal')) and sleeves == 'long':
                region[i] = 'skin' if along(i, BL['lowerarm01.' + s_][0], BL['wrist.' + s_][0]) > (BL['wrist.' + s_][0] - BL['lowerarm01.' + s_][0]).length - 0.012 else 'cloth'
            if b.startswith(('upperarm', 'lowerarm', 'shoulder')) and sleeves == 'short':
                region[i] = 'skin' if along(i, BL['upperarm01.' + s_][0], BL['lowerarm01.' + s_][0]) > 0.11 else 'cloth'
            if b.startswith(('lowerleg', 'foot', 'toe')):
                L = (BL['foot.' + s_][0] - BL['lowerleg01.' + s_][0]).length; t = along(i, BL['lowerleg01.' + s_][0], BL['foot.' + s_][0])
                if sleeves == 'short': region[i] = 'shoe' if t > L - 0.02 else ('cloth' if t < 0.04 else 'skin')
                else: region[i] = 'shoe' if t > L - 0.03 else 'legs'
    seat_z = min((v.co.z for v, r, k in zip(me.vertices, region, keep) if k and r in ('cloth', 'legs') and abs(v.co.y - hip.y) < 0.22 and v.co.z < hip.z + 0.05), default=0.0)
    low_z = min(v.co.z for v, k in zip(me.vertices, keep) if k)
    scalp = [v.co.copy() for v in me.vertices if any(gname[g.group] == 'scalp' and g.weight > 0.5 for g in v.groups)]
    headv = [v.co.copy() for v, r in zip(me.vertices, region) if r in ('head', 'hairS', 'lip')]
    # 옷: 근육의 굴곡을 지우고 살짝 부풀려 천처럼 보이게
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context='VERTS')
    reg = bm.verts.layers.int.new('reg'); CODE = dict(cloth=0, legs=1, skin=2, head=3, lip=4, hairS=5, eye=6, hair=7, shoe=8, collar=9)
    # (삭제 뒤에는 인덱스가 바뀌므로 좌표로 다시 찾는다)
    bm.free()
    bm = bmesh.new(); bm.from_mesh(me)
    lay = bm.verts.layers.int.new('reg')
    for v in bm.verts: v[lay] = CODE[region[v.index]] if keep[v.index] else -1
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[lay] < 0], context='VERTS')
    def taper(codes):          # 무리의 안쪽일수록 1, 가장자리에서 0
        w = {v: 1.0 if v[lay] in codes else 0.0 for v in bm.verts}
        for _ in range(3):
            w2 = {}
            for v in bm.verts:
                if w[v] == 0.0: w2[v] = 0.0; continue
                ns = [e.other_vert(v) for e in v.link_edges]; w2[v] = min(w[v], sum(w[n] for n in ns) / max(1, len(ns)))
            w = w2
        return w
    cl = [v for v in bm.verts if v[lay] in (0, 1, 8, 9)]
    inner = [v for v in cl if all(e.other_vert(v)[lay] in (0, 1, 8, 9) for e in v.link_edges)]
    for _ in range(10): bmesh.ops.smooth_vert(bm, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    w = taper((0, 1, 8, 9))
    for v in cl: v.co += v.normal * (cloth_push if v[lay] != 8 else 0.008) * w[v]
    w = taper((5, 7))
    for v in bm.verts:
        if v[lay] in (5, 7): v.co += v.normal * hair_push * (0.25 + 0.75 * w[v])
    # 자리 잡기: 엉덩이를 기준으로 돌리고 옮긴다
    dz = (seat - seat_z) if seat is not None else (floor - low_z)
    T = Matrix.Translation((at[0], at[1], dz)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation((-hip.x, -hip.y, 0))
    bmesh.ops.transform(bm, matrix=T, verts=bm.verts)
    bm.normal_update()
    # 재질: 면마다 꼭짓점 다수결
    order = ['cloth', 'legs', 'skin', 'skin', 'lip', 'hair', 'eye', 'hair', 'shoe', 'collar']
    slots = ['cloth', 'legs', 'skin', 'lip', 'hair', 'eye', 'shoe', 'collar']
    for f in bm.faces:
        c = {}
        for v in f.verts: c[v[lay]] = c.get(v[lay], 0) + 1
        code = max(sorted(c.items()), key=lambda kv: kv[1])[0]          # 동수면 옷 쪽으로: 경계가 들쭉날쭉하지 않게
        f.material_index = slots.index(order[code]); f.smooth = True
        f.tag = code in (3, 4, 5, 6, 7, 9)          # 얼굴 쪽 면
    # 몸과 얼굴을 다른 객체로 (얼굴은 따로 더 촘촘히 굽는다)
    def split(face_side, suffix, grp):
        b2 = bm.copy()
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.tag != face_side], context='FACES')
        m2 = bpy.data.meshes.new(name + suffix); b2.to_mesh(m2); b2.free()
        o = bpy.data.objects.new(name + suffix, m2); bpy.context.collection.objects.link(o)
        for s in slots: m2.materials.append(mats.get(s) or mats['cloth'])
        o['grp'] = grp; return o
    for f in bm.faces: pass
    body = split(False, '_body', 'fig'); face = split(True, '_face', 'face')
    bm.free()
    bpy.data.objects.remove(base, do_unlink=True); bpy.data.objects.remove(rig, do_unlink=True)
    sc = sum(scalp, Vector()) / max(1, len(scalp))
    h = max(((p - hjoint).dot(hup) for p in scalp), default=0.2)           # 목 관절에서 정수리까지
    crown = hjoint + hup * h + Vector((0, -0.012, 0))
    R3 = T.to_3x3()
    info = dict(neck=T @ nhead, neckdir=(R3 @ ndir).normalized(), crown=T @ crown, scalp=T @ sc, up=(R3 @ hup).normalized(), front=(R3 @ Vector((0, -1, 0))).normalized())
    return body, face, info

def hat_on(objs, info, drop=0.0):
    """원점에 +Z로 만든 모자 부품들을 머리 위에 머리의 기울기대로 얹는다."""
    q = Vector((0, 0, 1)).rotation_difference(info['up'])
    M = Matrix.Translation(info['crown'] + info['up'] * drop) @ q.to_matrix().to_4x4()
    for o in objs: o.matrix_world = M @ o.matrix_world

def band_on(objs, origin, up):
    """원점에 +Z로 만든 띠(옷깃 등)를 주어진 자리와 방향에 놓는다."""
    q = Vector((0, 0, 1)).rotation_difference(up); M = Matrix.Translation(origin) @ q.to_matrix().to_4x4()
    for o in objs: o.matrix_world = M @ o.matrix_world
