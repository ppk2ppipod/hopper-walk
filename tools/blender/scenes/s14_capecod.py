# 케이프 코드의 저녁 (Cape Cod Evening, 1939) — 흰 판잣집 문간에 앉은 남자가 풀밭의 콜리를 부르고, 팔짱 낀 여인은 고개를 숙인 채 집에 기대 섰다.
# 콜리는 남자를 보지 않고 숲 쪽에서 무언가를 듣는다. 왼쪽에는 검푸른 아카시아 숲, 저녁 해가 오른쪽 낮은 곳에서 비친다.
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(14)

C = dict(land='#8a7a3c', g1='#c2a04a', g2='#a8843a', g3='#d0b060', g4='#8a7a34', wh='#e6e4d6', tr='#f4f2e8', gz='#27343a', roofA='#4a4a4a', roofB='#3c3c3c', door='#5a4a3a', step='#b8b4a4', chim='#8c3b2a',
         tan='#a8743a', wf='#d8d2c0', t1='#1f3a36', t2='#24423c', t3='#19302c', t4='#2a4a40', trunk='#3a3630', shirt='#d8d4c4', pants='#3a4a5a', dress='#1f4a44', hairM='#6a5a4a', hairW='#7a5a3a')
M = M_(C, dict(land='green', wh='plaster', tr='plaster', roofA='plaster', roofB='plaster', t1='green', t2='green', t3='green', t4='green', step='plaster'))
B('land', -150, 150, -0.3, 0, -120, 90, M['land'], 'ground')
# 흰 집: 돌출 창, 장식 있는 문간, 문간의 돌계단
B('house', 3, 16, 0, 6.4, -12, -2, M['wh'], 'shell'); gable('roof', 3, 16, -12, -2, 6.4, 3.0, M['roofA'], M['roofB'], M['wh'], over=0.4, ridge='x')
B('bay', 8.4, 11.6, 0, 3.4, -2, -0.9, M['wh'], 'shell'); B('bayT', 8.2, 11.8, 3.4, 3.7, -2, -0.7, M['tr'], 'shell')
for i, x in enumerate((8.75, 10, 11.25)): B(f'bw{i}', x - 0.42, x + 0.42, 1.0, 2.9, -0.9, -0.86, M['gz'], 'shell'); B(f'bwt{i}', x - 0.5, x + 0.5, 2.9, 3.05, -0.9, -0.82, M['tr'], 'shell')
B('door', 4.6, 5.9, 0.4, 2.9, -2, -1.95, M['door'], 'shell'); B('doorH', 4.4, 6.1, 2.9, 3.1, -2, -1.8, M['tr'], 'shell')
Q('doorP', [(4.3, 3.1, -1.85), (6.2, 3.1, -1.85), (5.25, 3.7, -1.85)], M['tr'], 'shell', 0.06)
for i, x in enumerate((4.4, 5.98)): B(f'doorJ{i}', x, x + 0.14, 0.4, 2.9, -2, -1.84, M['tr'], 'shell')
B('step', 4.2, 6.3, 0, 0.4, -2, -1.1, M['step'], 'shell')
wins('wA', 'x', -2, 12.2, 15.6, 1.1, 2, 0.95, 1.9, M['gz'], M['tr'], 'shell'); wins('wB', 'x', -2, 3.6, 15.6, 4.1, 4, 0.95, 1.6, M['gz'], M['tr'], 'shell')
wins('wC', 'z', 3 - 0.06, -11, -3, 1.1, 3, 0.95, 1.9, M['gz'], M['tr'], 'shell')
B('chim', 12.6, 13.4, 8.6, 10.6, -7.6, -6.8, M['chim'], 'shell')
# 키 큰 마른 풀밭: 가늘게 휘는 풀잎 수천 장을 한 덩어리로 (개의 다리가 풀에 묻힌다)
GM = [M[k] for k in ('g1', 'g2', 'g3', 'g4')]
bm = bmesh.new(); me = bpy.data.meshes.new('grass')
for i in range(9000):
    x = -36 + R.random() * 42; z = -6 + R.random() * 26
    if x > 2.6 and z < -0.8: continue
    h = 0.45 + R.random() * 0.55; w = 0.018 + R.random() * 0.02; a = R.random() * math.pi; lx, lz = (R.random() - 0.5) * 0.35, (R.random() - 0.5) * 0.35
    ca, sa = math.cos(a) * w, math.sin(a) * w
    v = [bm.verts.new((x - ca, -(z - sa), 0)), bm.verts.new((x + ca, -(z + sa), 0)), bm.verts.new((x + lx, -(z + lz), h))]
    f = bm.faces.new(v); f.material_index = i % 4
bm.to_mesh(me); bm.free(); go = bpy.data.objects.new('grass', me); col.objects.link(go)
for m in GM: me.materials.append(m)
go['grp'] = 'props'
# 풀밭에 선 콜리: 머리는 숲(왼쪽) 쪽을 향하고 귀를 세웠다
BL('dogB', 0.3, 0.62, 2.45, 0.22, M['tan'], 'props', 2.3, 1.0, 0.95); BL('dogC', -0.2, 0.62, 2.45, 0.22, M['wf'], 'props', 1.1, 1.15, 1.0)
BL('dogH', -0.5, 0.92, 2.45, 0.14, M['tan'], 'props', 1.0, 1.0, 0.9); BL('dogS', -0.68, 0.88, 2.45, 0.08, M['wf'], 'props', 1.6, 0.8, 0.8)
for i, z in enumerate((2.38, 2.52)): CY(f'dogE{i}', -0.46, 1.0, z, 0.04, 0.13, M['tan'], 'props', seg=6, r2=0.005)
for i, (x, z) in enumerate([(-0.12, 2.36), (-0.12, 2.54), (0.68, 2.36), (0.68, 2.54)]): CY(f'dogL{i}', x, 0, z, 0.04, 0.5, M['wf'], 'props', seg=8)
BL('dogT', 1.02, 0.45, 2.45, 0.08, M['tan'], 'props', 3.4, 1.0, 1.0)
# 집을 삼킬 듯 다가오는 검푸른 숲
for i in range(60):
    x = -70 + R.random() * 62; z = -50 + R.random() * 44
    if x > -10 and z > -6: continue
    TREE(f'tr{i}', x, z, 3.2 + R.random() * 2.6, 6 + R.random() * 4, M[('t1', 't2', 't3', 't4')[i % 4]], M['trunk'])
for i in range(14): TREE(f'tb{i}', -10 + R.random() * 60, -60 + R.random() * 40, 4 + R.random() * 3, 8 + R.random() * 4, M['t1'], M['trunk'])
B('wood', -90, 90, 0, 9, -66, -58, M['t3'], 'far')

# 문간에 앉은 남자: 흰 셔츠에 짙은 바지, 몸을 앞으로 숙이고 개를 본다
man = human('man', (5.0, 1.3), math.radians(-62), 'read', fm(M['shirt'], SKIN, M['hairM'], legs=M['pants']), dict(age=0.55, weight=0.5), seat=0.42, cloth_push=0.016, collar=True); collar('man', man)
# 팔짱 낀 여인: 짙은 초록 원피스, 고개를 숙이고 집 모퉁이에 기대 섰다
w = human('woman', (6.7, 1.5), math.radians(-40), 'arms', fm(M['dress'], SKINW, M['hairW'], FACE['lipW'], legs=SKINW), dict(gender=0.0, age=0.45, weight=0.55), floor=0.0, skirt=True, cloth_push=0.016, hair_push=0.02); bun('woman', w, M['hairW'])

sun('sun', (-0.75, 0.26, -0.7), 3.2, (1.0, 0.86, 0.66), angle=2.0)
world((0.42, 0.50, 0.56), 0.8)
finish_scene('capecod', (-1.5, -10.5, 1.8), (3.5, 1.5, 1.6), 48, close=((3.0, -6.0, 1.3), (5.6, 1.3, 1.0), 36))
