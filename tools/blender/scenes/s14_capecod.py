# 케이프 코드의 저녁 (Cape Cod Evening, 1939) — 저녁 해가 낮게 비치는 흰 판잣집 앞.
# 오른쪽 절반: 흰 판벽의 집 정면(위는 잘렸다). 왼쪽에 내다 붙은 돌출 창, 가운데 흰 장식 박공과 까치발을 단 문, 오른쪽에 커튼 친 창, 아래에 붉은 띠.
# 돌출 창 앞에 청록 원피스의 금발 여인이 팔짱을 끼고 고개를 숙였고, 문간 돌계단에는 흰 민소매 셔츠의 남자가 걸터앉아 몸을 숙이고 개에게 손을 내민다.
# 가운데 왼쪽 마른 풀밭에 콜리가 귀를 세우고 숲 쪽(왼쪽)을 본다. 왼쪽 위로는 푸르스름한 아카시아 숲, 아래에 가는 줄기들.
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(14)

C = dict(land='#b8955a', g1='#d8b878', g2='#c8a060', g3='#e2c890', g4='#b08a50', wh='#ecebe2', whS='#dcdad0', line='#cfcdc2', tr='#f6f5ee', red='#a8402c', gz='#3a3a3c', cur='#e8e4d4', frame='#8a4a30',
         door='#dfded4', step='#c8c4b4', t1='#2c4a6e', t2='#36587a', t3='#24405e', t4='#40668a', trunk='#4a4a4c', woods='#1e3450',
         tan='#b0703a', wf='#ece6d6', shirt='#ecebe4', pants='#2a2c34', hairM='#7a6040', dress='#2a6a5e', blond='#d8b870')
M = M_(C, dict(land='green', wh='plaster', whS='plaster', tr='plaster', door='plaster', step='plaster', t1='green', t2='green', t3='green', t4='green', woods='green'))
B('land', -150, 150, -0.3, 0, -120, 90, M['land'], 'ground'); B('field', -40, 30, 0, 0.02, -3, 30, M['g3'], 'ground')

# ---------- 집 정면 (z = -2) ----------
FZ = -2.0
B('house', 3.4, 14, 0, 8.5, FZ - 9, FZ, M['wh'], 'shell')
y = 0.5
while y < 8.5: B(f'cl{y:.2f}', 3.4, 14, y, y + 0.025, FZ, FZ + 0.025, M['line'], 'shell'); y += 0.2
B('found', 0.6, 14, 0, 0.32, FZ - 0.05, FZ + 0.06, M['red'], 'shell')
# 돌출 창: 정면에서 내다 붙은 세 면 (앞면 + 비스듬한 양옆), 위에 처마와 붉은 지붕 띠
BZ = FZ + 1.1
B('bayF', 1.25, 3.0, 0, 3.25, BZ - 0.1, BZ, M['wh'], 'shell')
Q('bayL', [(0.6, 0, FZ), (1.25, 0, BZ), (1.25, 3.25, BZ), (0.6, 3.25, FZ)], M['whS'], 'shell', 0.08); Q('bayR', [(3.0, 0, BZ), (3.4, 0, FZ), (3.4, 3.25, FZ), (3.0, 3.25, BZ)], M['whS'], 'shell', 0.08)
B('bayFound', 0.6, 3.4, 0, 0.32, FZ, BZ + 0.05, M['red'], 'shell')
Q('bayRoof', [(0.4, 3.25, FZ), (3.6, 3.25, FZ), (3.15, 3.25, BZ + 0.25), (1.1, 3.25, BZ + 0.25)], M['tr'], 'shell', 0.2)
Q('bayRoofR', [(0.5, 3.45, FZ), (3.5, 3.45, FZ), (3.1, 3.45, BZ + 0.2), (1.15, 3.45, BZ + 0.2)], M['red'], 'shell', 0.06)
for i, (a, b) in enumerate([(1.45, 2.05), (2.2, 2.8)]):
    B(f'bw{i}', a, b, 1.1, 2.75, BZ, BZ + 0.03, M['gz'], 'shell'); B(f'bwc{i}', a + 0.05, b - 0.05, 1.9, 2.7, BZ + 0.03, BZ + 0.045, M['cur'], 'shell')
    B(f'bwf{i}', a - 0.06, b + 0.06, 1.05, 2.8, BZ - 0.01, BZ + 0.025, M['frame'], 'shell')
Q('bwL', [(0.75, 1.1, FZ + 0.25), (1.1, 1.1, BZ - 0.15), (1.1, 2.75, BZ - 0.15), (0.75, 2.75, FZ + 0.25)], M['gz'], 'shell', 0.02)
B('bayPanel', 1.3, 2.95, 0.4, 0.95, BZ, BZ + 0.03, M['whS'], 'shell')
# 문: 흰 장식 박공, 까치발, 세로 판, 돌계단
B('door', 4.15, 5.05, 0.32, 2.75, FZ, FZ + 0.05, M['door'], 'shell')
for x in (4.3, 4.7): B(f'dp{x}', x, x + 0.22, 1.5, 2.55, FZ + 0.05, FZ + 0.07, M['whS'], 'shell')
for x in (3.75, 5.15): B(f'pil{x}', x, x + 0.3, 0.32, 3.0, FZ, FZ + 0.18, M['tr'], 'shell'); B(f'brk{x}', x, x + 0.3, 2.6, 3.05, FZ + 0.1, FZ + 0.55, M['tr'], 'shell', bevel=0.05)
B('hood', 3.6, 5.6, 3.05, 3.25, FZ, FZ + 0.65, M['tr'], 'shell'); Q('ped', [(3.55, 3.25, FZ + 0.6), (5.65, 3.25, FZ + 0.6), (4.6, 3.8, FZ + 0.6)], M['tr'], 'shell', 0.15)
B('step', 3.9, 5.4, 0, 0.36, FZ, FZ + 0.75, M['step'], 'shell')
# 오른쪽 창: 주황 갈색 창틀, 커튼
B('rw', 7.2, 8.4, 1.1, 3.0, FZ, FZ + 0.03, M['gz'], 'shell'); B('rwc', 7.25, 8.35, 1.1, 2.3, FZ + 0.03, FZ + 0.045, M['cur'], 'shell')
B('rwf', 7.1, 8.5, 1.0, 3.1, FZ - 0.01, FZ + 0.025, M['frame'], 'shell'); B('rwt', 7.0, 8.6, 3.1, 3.3, FZ, FZ + 0.12, M['tr'], 'shell')
for x in (7.0, 8.45): B(f'rws{x}', x, x + 0.15, 0.95, 3.3, FZ, FZ + 0.1, M['tr'], 'shell')
B('uw', 4.1, 5.3, 5.2, 7.6, FZ, FZ + 0.03, M['gz'], 'shell'); B('uwf', 4.0, 5.4, 5.1, 7.7, FZ - 0.01, FZ + 0.025, M['frame'], 'shell')
B('corner', 3.3, 3.45, 0, 8.5, FZ, FZ + 0.12, M['tr'], 'shell')

# ---------- 키 큰 마른 풀밭 ----------
bm = bmesh.new(); me = bpy.data.meshes.new('grass')
for i in range(16000):
    x = -26 + R.random() * 44; z = -3 + R.random() * 10.5
    if x > 0.4 and z < FZ + 1.3: continue
    h = 0.4 + R.random() * 0.45; w = 0.012 + R.random() * 0.012; a = R.random() * math.pi; lx, lz = 0.15 + (R.random() - 0.3) * 0.3, (R.random() - 0.5) * 0.3
    ca, sa = math.cos(a) * w, math.sin(a) * w
    f = bm.faces.new([bm.verts.new((x - ca, -(z - sa), 0)), bm.verts.new((x + ca, -(z + sa), 0)), bm.verts.new((x + lx, -(z + lz), h))]); f.material_index = i % 4
bm.to_mesh(me); bm.free(); go = bpy.data.objects.new('grass', me); col.objects.link(go)
for k_ in ('g1', 'g2', 'g3', 'g4'): me.materials.append(M[k_])
go['grp'] = 'props'

# ---------- 콜리: 귀를 세우고 왼쪽(숲)을 본다 ----------
DX, DZ = -0.2, 2.6
BL('dogB', DX + 0.15, 0.52, DZ, 0.22, M['tan'], 'props', 2.4, 1.0, 1.0); BL('dogRuff', DX - 0.3, 0.56, DZ, 0.24, M['wf'], 'props', 1.0, 1.15, 1.1)
BL('dogH', DX - 0.52, 0.82, DZ, 0.13, M['tan'], 'props', 1.1, 1.0, 0.95); BL('dogS', DX - 0.72, 0.78, DZ, 0.09, M['wf'], 'props', 1.9, 0.62, 0.7)
for i, dz in enumerate((-0.07, 0.07)): CY(f'dogE{i}', DX - 0.47, 0.9, DZ + dz, 0.04, 0.13, M['tan'], 'props', seg=6, r2=0.005)
for i, (x, z) in enumerate([(DX - 0.25, DZ - 0.09), (DX - 0.25, DZ + 0.09), (DX + 0.55, DZ - 0.09), (DX + 0.55, DZ + 0.09)]): CY(f'dogL{i}', x, 0, z, 0.04, 0.42, M['wf'], 'props', seg=8)
BL('dogT', DX + 0.85, 0.45, DZ, 0.1, M['tan'], 'props', 3.0, 0.9, 1.0); BL('dogTt', DX + 1.12, 0.4, DZ, 0.07, M['wf'], 'props', 1.6, 0.9, 1.0)

# ---------- 푸르스름한 아카시아 숲: 가는 줄기 위로 뭉게뭉게 ----------
for i in range(70):
    x = -26 + R.random() * 27; z = -4 - R.random() * 22
    h = 5 + R.random() * 4; CY(f'tk{i}', x, 0, z, 0.08 + R.random() * 0.05, h * 0.6, M['trunk'], 'far', seg=6)
    for j in range(6): BL(f'tf{i}_{j}', x + (R.random() - 0.5) * 2.2, h * (0.55 + j * 0.09), z + (R.random() - 0.5) * 1.6, 0.6 + R.random() * 0.6, M[('t1', 't2', 't3', 't4')[(i + j) % 4]], 'far', 1.6, 0.55, 1.2)
B('woods', -90, 3, 0, 9, -60, -26, M['woods'], 'far')

# ---------- 사람 ----------
w = human('woman', (2.1, -(BZ + 0.45)), math.radians(-12), 'armsdown', fm(M['dress'], SKINW, M['blond'], FACE['lipW'], legs=SKINW), dict(gender=0.0, age=0.45, weight=0.55), floor=0.0, skirt=True, cloth_push=0.016, hair_push=0.02)
bun('woman', w, M['blond'])
FM = fm(M['shirt'], SKIN, M['hairM'], legs=M['pants'])
man = human('man', (4.65, -(FZ + 0.85)), math.radians(-55), 'call', FM, dict(age=0.55, weight=0.5), seat=0.38, sleeves='short', cloth_push=0.014, collar=False)

sun('sun', (-0.82, 0.3, -0.45), 3.6, (1.0, 0.88, 0.70), angle=2.0)
world((0.46, 0.54, 0.62), 0.75)
finish_scene('capecod', (1.4, -10.5, 1.6), (3.0, 1.0, 1.7), 40, close=((2.0, -6.0, 1.3), (3.4, 1.2, 1.0), 34))
