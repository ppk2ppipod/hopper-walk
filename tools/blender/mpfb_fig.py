# MPFB(MakeHuman)로 사람을 만들고, 자세를 잡고, 옷·살·머리칼을 색면으로 나눈다.
# 호퍼의 인물처럼 단순한 색면이되, 얼굴과 손은 실제 사람의 비례를 갖는다.
# 뼈대는 그대로 남겨 앱에서 숨 쉬고 고개를 돌릴 수 있게 한다.
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion
from bl_ext.blender_org.mpfb.services.humanservice import HumanService

SKIN_BONES = ('head', 'jaw', 'special', 'oris', 'tongue', 'levator', 'eye.', 'orbicularis', 'temporalis', 'oculi', 'risorius', 'neck')
HAND_BONES = ('wrist', 'finger', 'metacarpal')
FOOT_BONES = ('foot', 'toe')
CODE = dict(cloth=0, legs=1, skin=2, head=3, lip=4, hairS=5, eye=6, shoe=8)
SLOT_OF = {0: 'cloth', 1: 'legs', 2: 'skin', 8: 'shoe', 3: 'skinF', 4: 'lipF', 5: 'hairF', 6: 'eyeF'}
SLOTS = ['cloth', 'legs', 'skin', 'shoe', 'skinF', 'lipF', 'hairF', 'eyeF']
_FCOPY = {}

def _face_copy(m):
    """얼굴용 재질 사본 (얼굴 그림판에 굽기 위해 몸의 재질과 구분한다)."""
    if m.name not in _FCOPY:
        c = m.copy(); c.name = m.name + '_F'; c['atlas'] = 'face'; _FCOPY[m.name] = c
    return _FCOPY[m.name]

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
    # 탁자 앞에 앉아 찻잔을 내려다보는 사람
    'cup': dict(spine=(2, 5, 8, 10, 12), neck=(14, 12, 10), head=12, thigh=(0.07, -1, -0.06), shin=(0.0, -0.10, -1),
                armL=((0.24, -0.70, -0.68), (-0.20, -0.96, -0.04)), armR=((-0.22, -0.72, -0.66), (0.30, -0.94, -0.02))),
    # 고개를 푹 숙이고 찻잔을 들여다보는 사람 (오토맷)
    'teacup': dict(spine=(3, 7, 11, 14, 16), neck=(24, 22, 20), head=24, thigh=(0.07, -1, -0.06), shin=(0.0, -0.10, -1),
                   armL=((0.24, -0.70, -0.68), (-0.20, -0.96, -0.04)), armR=((-0.22, -0.72, -0.66), (0.30, -0.94, -0.02))),
    # 서서 오른손으로 서류함 서랍을 뒤지며 고개를 숙여 아래를 보는 사람 (뉴욕의 사무실)
    'file': dict(spine=(0, 1, 3, 5, 6), neck=(14, 14, 12), head=18, thigh=None, shin=None,
                 armL=((0.42, -0.40, -0.81), (0.42, -0.62, 0.66)), armR=((-0.14, -0.06, -0.99), (-0.10, -0.16, -0.98))),
    # 팔짱을 끼고 서서 상대를 보며 말을 거는 사람 (고개를 조금 숙임)
    'talk': dict(spine=(0, 1, 2, 3, 3), neck=(8, 8, 8), head=12, thigh=None, shin=None,
                 armL=((0.16, -0.26, -0.95), (-0.94, -0.32, 0.10)), armR=((-0.16, -0.26, -0.95), (0.94, -0.34, 0.02))),
    # 난간에 기대 서서 고개를 숙인 사람: 두 손은 뒤로 (여름 저녁)
    'downcast': dict(spine=(-4, -2, 1, 4, 6), neck=(16, 18, 20), head=22, thigh=None, shin=None,
                     armL=((0.16, 0.22, -0.96), (0.06, 0.20, -0.98)), armR=((-0.16, 0.22, -0.96), (-0.06, 0.20, -0.98))),
    # 침대 가장자리에 앉아 몸을 앞으로 숙이고 무릎 위의 종이를 내려다보는 사람 (호텔 방)
    'lapread': dict(spine=(8, 16, 24, 28, 30), neck=(36, 36, 34), head=26, thigh=(0.08, -1, -0.04), shin=(0.0, -0.10, -1),
                    armL=((0.10, -0.40, -0.91), (-0.22, -0.84, -0.50)), armR=((-0.10, -0.40, -0.91), (0.22, -0.84, -0.50))),
    # 팔짱을 끼고 서서 고개를 숙인 사람 (케이프 코드의 저녁)
    'armsdown': dict(spine=(0, 1, 2, 4, 5), neck=(14, 14, 14), head=18, thigh=None, shin=None,
                     armL=((0.16, -0.26, -0.95), (-0.94, -0.32, 0.10)), armR=((-0.16, -0.26, -0.95), (0.94, -0.34, 0.02))),
    # 문간에 걸터앉아 몸을 앞으로 숙이고 한 손을 내밀어 개를 부르는 사람
    'call': dict(spine=(10, 18, 26, 30, 32), neck=(22, 16, 10), head=4, thigh=(0.12, -1, 0.10), shin=(0.0, 0.10, -1),
                 armL=((0.18, -0.30, -0.94), (0.02, -0.70, -0.72)), armR=((-0.10, -0.86, -0.50), (-0.06, -0.96, -0.20))),
    # 안락의자에 깊이 기대 다리를 앞으로 뻗고 무릎 위의 책을 읽는 사람 (호텔 로비의 젊은 여인)
    'lounge': dict(spine=(-16, -12, -6, 0, 4), neck=(16, 18, 18), head=20, thigh=(0.06, -1, 0.14), shin=(0.0, -0.75, -0.66),
                   armL=((0.16, -0.30, -0.94), (-0.16, -0.86, 0.48)), armR=((-0.16, -0.30, -0.94), (0.16, -0.86, 0.48))),
    # 의자에 기대앉아 두 손을 무릎에 둔 사람 (객석·열차·로비)
    'lap': dict(spine=(-4, -2, 2, 5, 7), neck=(8, 6, 4), head=4, thigh=(0.09, -1, -0.04), shin=(0.0, -0.12, -1),
                armL=((0.14, -0.22, -0.96), (-0.16, -0.90, -0.40)), armR=((-0.14, -0.22, -0.96), (0.16, -0.90, -0.40))),
    # 무릎 위의 책이나 신문을 읽는 사람
    'read': dict(spine=(0, 4, 9, 13, 16), neck=(22, 20, 16), head=18, thigh=(0.09, -1, -0.04), shin=(0.0, -0.12, -1),
                 armL=((0.20, -0.40, -0.90), (-0.22, -0.90, 0.36)), armR=((-0.20, -0.40, -0.90), (0.22, -0.90, 0.36))),
    # 서서 한 손을 턱에 괴고 생각에 잠긴 사람
    'think': dict(spine=(0, 1, 3, 5, 6), neck=(12, 12, 10), head=14, thigh=None, shin=None,
                  armL=((0.12, -0.22, -0.97), (-0.92, -0.38, -0.02)), armR=((-0.10, -0.38, -0.92), (0.22, -0.34, 0.92))),
    # 그냥 서 있는 사람 (팔을 늘어뜨림)
    'stand': dict(spine=(0, 1, 2, 3, 3), neck=(4, 3, 2), head=2, thigh=None, shin=None,
                  armL=((0.14, -0.04, -0.99), (0.10, -0.14, -0.98)), armR=((-0.14, -0.04, -0.99), (-0.10, -0.14, -0.98))),
    # 팔짱을 낀 채 선 사람
    'arms': dict(spine=(0, 1, 2, 3, 3), neck=(4, 3, 2), head=2, thigh=None, shin=None,
                 armL=((0.16, -0.26, -0.95), (-0.94, -0.32, 0.10)), armR=((-0.16, -0.26, -0.95), (0.94, -0.34, 0.02))),
    # 책상에 앉아 서류를 보는 사람
    'desk': dict(spine=(3, 8, 13, 17, 19), neck=(20, 18, 14), head=14, thigh=(0.09, -1, -0.04), shin=(0.0, -0.08, -1),
                 armL=((0.26, -0.66, -0.70), (-0.30, -0.94, -0.10)), armR=((-0.26, -0.66, -0.70), (0.30, -0.94, -0.10))),
    # 카운터 아래로 몸을 숙인 점원
    'bend': dict(spine=(14, 24, 32, 38, 42), neck=(26, 12, 0), thigh=None, shin=None,
                 armL=((0.10, -0.42, -0.90), (-0.06, -0.62, -0.78)), armR=((-0.10, -0.42, -0.90), (0.06, -0.62, -0.78))),
    # 카운터 안에서 몸을 앞으로 숙여 일하며, 고개는 들어 손님 쪽을 보는 점원 (밤을 지새우는 사람들)
    'counter': dict(spine=(10, 18, 26, 32, 34), neck=(30, 22, 14), head=-4, thigh=None, shin=None,
                    armL=((0.16, -0.40, -0.90), (-0.04, -0.70, -0.72)), armR=((-0.16, -0.40, -0.90), (0.04, -0.70, -0.72))),
}

def human(name, at, yaw, pose, mats, macro, seat=None, floor=0.0, sleeves='long', cloth_push=0.016, hair_push=0.006, collar=False, skirt=False, look=0.0):
    """mats: dict(cloth, legs, skin, hair, lip, eye, shoe).  look: 고개를 세로축 둘레로 돌리는 각(도, 위에서 보아 반시계가 +).  반환: dict(rig, obj, 머리 정보…)"""
    md = dict(gender=1.0, age=0.5, muscle=0.5, weight=0.5, proportions=0.5, height=0.5, cupsize=0.5, firmness=0.5,
              race=dict(asian=0.0, caucasian=1.0, african=0.0)); md.update(macro)
    base = HumanService.create_human(mask_helpers=False, scale=0.1, macro_detail_dict=md)
    rig = HumanService.add_builtin_rig(base, 'default'); rig.name = name + '_rig'
    bpy.context.view_layer.update()
    # 얼굴형(셰이프 키)을 굳힌 새 메시로 옮긴다. 꼭짓점 무리(뼈 가중치)는 이름 순서를 그대로 잇는다
    ev = base.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = bpy.data.meshes.new_from_object(ev); me.name = name
    obj = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(obj)
    for g in base.vertex_groups: obj.vertex_groups.new(name=g.name)
    gname = {g.index: g.name for g in obj.vertex_groups}
    bones = set(b.name for b in rig.data.bones)
    BL = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
    bpy.data.objects.remove(base, do_unlink=True)
    REST = [v.co.copy() for v in me.vertices]

    # ---- 꼭짓점마다: 어느 부분인가
    region = []; keep = []; dom = []; scalp_f = []
    for v in me.vertices:
        names = {gname[g.group]: g.weight for g in v.groups}
        is_eye = 'helper-l-eye' in names or 'helper-r-eye' in names
        keep.append('body' in names or is_eye)
        best = max(((w, n) for n, w in names.items() if n in bones), default=(0, ''))[1]; dom.append(best)
        if is_eye: r = 'eye'
        elif best.startswith(SKIN_BONES): r = 'head'
        elif best.startswith(HAND_BONES): r = 'skin'
        elif best.startswith(FOOT_BONES): r = 'shoe'
        elif best.startswith('lowerarm') or best.startswith('upperarm02'): r = 'skin' if sleeves == 'short' else 'cloth'
        elif best.startswith('lowerleg'): r = 'skin' if sleeves == 'short' else 'legs'
        elif best.startswith('upperleg'): r = 'cloth' if (sleeves == 'short' or skirt) else 'legs'
        else: r = 'cloth'
        if r == 'head' and names.get('lips', 0) > 0.5: r = 'lip'
        sc = names.get('scalp', 0) > 0.5; scalp_f.append(sc)
        if r == 'head' and sc: r = 'hairS'
        region.append(r)
    # 옷과 살의 경계를 매끈하게: 이웃의 다수결로 몇 번 고른다
    nb = [[] for _ in me.vertices]
    for e in me.edges: a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    soft = ('cloth', 'legs', 'skin', 'head', 'shoe')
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
    n0, n1 = BL['neck01'][0], BL['neck02'][0]
    for i, r in enumerate(region):
        if not keep[i] or r in ('eye', 'lip', 'hairS'): continue
        b = dom[i]
        if b.startswith(('neck', 'spine01', 'spine02', 'clavicle', 'head', 'jaw')) and r in soft:
            t = along(i, n0, n1); rad = ((REST[i] - n0) - (n1 - n0).normalized() * t).length
            if rad < 0.10 and t > -0.06: region[i] = 'cloth' if t < (0.012 if collar else -0.035) else 'head'
        for s_ in ('L', 'R'):
            if not b.endswith('.' + s_): continue
            if b.startswith(('lowerarm', 'wrist', 'finger', 'metacarpal')) and sleeves == 'long':
                region[i] = 'skin' if along(i, BL['lowerarm01.' + s_][0], BL['wrist.' + s_][0]) > (BL['wrist.' + s_][0] - BL['lowerarm01.' + s_][0]).length - 0.012 else 'cloth'
            if b.startswith(('upperarm', 'lowerarm', 'shoulder')) and sleeves == 'short':
                region[i] = 'skin' if along(i, BL['upperarm01.' + s_][0], BL['lowerarm01.' + s_][0]) > 0.11 else 'cloth'
            if b.startswith(('lowerleg', 'foot', 'toe')):
                L = (BL['foot.' + s_][0] - BL['lowerleg01.' + s_][0]).length; t = along(i, BL['lowerleg01.' + s_][0], BL['foot.' + s_][0])
                if sleeves == 'short': region[i] = 'shoe' if t > L - 0.02 else ('cloth' if t < 0.04 else 'skin')
                elif skirt: region[i] = 'shoe' if t > L - 0.02 else ('cloth' if t < 0.03 else 'legs')
                else: region[i] = 'shoe' if t > L - 0.03 else 'legs'

    # ---- 메시 다듬기 (선 자세에서): 보조 형상 삭제, 옷을 천처럼, 머리칼에 두께
    bm = bmesh.new(); bm.from_mesh(me)
    lay = bm.verts.layers.int.new('reg'); lsc = bm.verts.layers.int.new('is_scalp')
    for v in bm.verts: v[lay] = CODE[region[v.index]] if keep[v.index] else -1; v[lsc] = 1 if scalp_f[v.index] else 0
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
    CL = (0, 1, 8)
    cl = [v for v in bm.verts if v[lay] in CL]
    inner = [v for v in cl if all(e.other_vert(v)[lay] in CL for e in v.link_edges)]
    for _ in range(10): bmesh.ops.smooth_vert(bm, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    w = taper(CL)
    for v in cl: v.co += v.normal * (cloth_push if v[lay] != 8 else 0.008) * w[v]
    w = taper((5,))
    for v in bm.verts:
        if v[lay] == 5: v.co += v.normal * hair_push * (0.25 + 0.75 * w[v])
    bm.normal_update()
    for f in bm.faces:           # 재질: 면마다 꼭짓점 다수결 (동수면 옷 쪽으로)
        c = {}
        for v in f.verts: c[v[lay]] = c.get(v[lay], 0) + 1
        code = max(sorted(c.items()), key=lambda kv: kv[1])[0]
        f.material_index = SLOTS.index(SLOT_OF[code]); f.smooth = True
    bm.to_mesh(me); bm.free()
    src = dict(cloth=mats['cloth'], legs=mats.get('legs') or mats['cloth'], skin=mats['skin'], shoe=mats['shoe'],
               skinF=_face_copy(mats['skin']), lipF=_face_copy(mats['lip']), hairF=_face_copy(mats['hair']), eyeF=_face_copy(mats['eye']))
    for s in SLOTS: me.materials.append(src[s])
    obj['grp'] = 'figs'

    # ---- 뼈대에 묶고 자세를 잡는다
    obj.parent = rig; mod = obj.modifiers.new('arm', 'ARMATURE'); mod.object = rig
    P = POSES[pose]
    bpy.context.view_layer.objects.active = rig
    curl = P.get('curl', 24)
    for s_ in ('L', 'R'):            # 손가락을 손바닥 쪽으로 조금 말아 쥔다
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
    pb = rig.pose.bones['head']; bpy.context.view_layer.update(); M = pb.matrix.copy()      # 고개: 목보다 조금 더 숙인다
    pb.matrix = Matrix.Translation(M.to_translation()) @ Matrix.Rotation(math.radians(P.get('head', 14)), 4, 'X') @ M.to_3x3().to_4x4()
    bpy.context.view_layer.update()
    if look:                                                                                  # 고개를 옆으로 돌린다 (세로축 둘레)
        M = pb.matrix.copy(); pb.matrix = Matrix.Translation(M.to_translation()) @ Matrix.Rotation(math.radians(look), 4, 'Z') @ M.to_3x3().to_4x4()
        bpy.context.view_layer.update()
    pn = rig.pose.bones['neck01']; nhead = pn.head.copy(); ndir = (pn.tail - pn.head).normalized()
    hup = (pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, 1))).normalized(); hjoint = pb.head.copy()
    hip = rig.pose.bones['spine05'].head.copy()

    # ---- 자리 잡기: 자세를 잡은 뒤의 좌표로 엉덩이·발 높이를 재고 뼈대째 옮긴다
    evo = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()); pco = [v.co.copy() for v in evo.data.vertices]
    reg = [d.value for d in me.attributes['reg'].data]; scf = [d.value for d in me.attributes['is_scalp'].data]
    seat_z = min((p.z for p, r in zip(pco, reg) if r in (0, 1) and abs(p.y - hip.y) < 0.22 and p.z < hip.z + 0.05), default=0.0)
    low_z = min(p.z for p in pco)
    dz = (seat - seat_z) if seat is not None else (floor - low_z)
    T = Matrix.Translation((at[0], at[1], dz)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation((-hip.x, -hip.y, 0))
    rig.matrix_world = T; bpy.context.view_layer.update()
    scalp = [p for p, s in zip(pco, scf) if s]
    sc = sum(scalp, Vector()) / max(1, len(scalp))
    h = max(((p - hjoint).dot(hup) for p in scalp), default=0.2)           # 목 관절에서 정수리까지
    crown = hjoint + hup * h + Vector((0, -0.012, 0)); R3 = T.to_3x3()
    return dict(rig=rig, obj=obj, neck=T @ nhead, neckdir=(R3 @ ndir).normalized(), crown=T @ crown, scalp=T @ sc,
                up=(R3 @ hup).normalized(), front=(R3 @ Vector((0, -1, 0))).normalized())

def place(objs, origin, up):
    """원점에 +Z로 만든 부품(모자·옷깃)을 주어진 자리와 방향에 놓는다."""
    q = Vector((0, 0, 1)).rotation_difference(up); M = Matrix.Translation(origin) @ q.to_matrix().to_4x4()
    for o in objs: o.matrix_world = M @ o.matrix_world

def attach(fig, objs, bone):
    """제자리에 놓인 부품을 인물의 메시에 합치고 한 뼈에 묶는다 (뼈가 움직이면 함께 움직인다)."""
    rig, obj = fig['rig'], fig['obj']
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    for o in objs:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.convert(target='MESH')                               # 수정자 적용
        X = pb.bone.matrix_local @ pb.matrix.inverted() @ rig.matrix_world.inverted() @ o.matrix_world
        o.data.transform(X); o.matrix_world = rig.matrix_world.copy()
        g = o.vertex_groups.new(name=bone); g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    obj.select_set(True); bpy.context.view_layer.objects.active = obj
    bpy.ops.object.join(); bpy.context.view_layer.update()
