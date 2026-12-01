# 주유소 (Gas, 1940) — 해 질 녘, 숲 가의 외딴 주유소. 길은 왼쪽 아래에서 들어와 왼쪽 숲으로 휘어 사라지고, 길가에 주황빛 마른 풀.
# 가운데: 흰 유리 구슬을 인 붉은 주유기 셋이 앞에서 오른쪽 뒤로 비스듬히 줄지어 섰고, 맨 앞 주유기 곁에서 조끼 차림의 주인이 일한다.
# 오른쪽: 붉은 지붕과 작은 탑을 얹은 흰 판잣집 주유소, 불 켜진 창. 그 앞 높은 기둥(아래는 붉다)에 팔을 내어 흰 간판을 매달았다.
# 뒤로는 짙은 숲이 가로막고, 하늘은 잿빛 푸른 저녁.
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(9)

C = dict(land='#4a5a3a', road='#7a7a72', apron='#c8c4b0', grassO='#c8783a', grassO2='#b86a30', grassG='#6a7a3a', white='#e8e6dc', whiteS='#d4d2c6', roofR='#a8382a', trim='#2a2a26',
         pump='#c8302a', pumpD='#902420', dial='#f0ecd8', globeR='#c8302a', isle='#b8b4a4', pole='#ecebe4', poleR='#c8302a', signW='#f2f0e4', horse='#c8302a', hose='#2a2a28',
         t1='#1e3424', t2='#24402c', t3='#18281c', t4='#2c4a30', trunk='#2a2a22', shirt='#d8d4c4', vest='#2a2e3a', pants='#2a2e3a', hairG='#6a5a4a')
M = M_(C, dict(land='green', road='plaster', apron='plaster', white='plaster', whiteS='plaster', roofR='plaster', t1='green', t2='green', t3='green', t4='green'))
GLOBE = mat('globe', '#f6eed8', vary=0.0, emit=1.3); WINL = mat('winl', '#f4ead0', vary=0.05, emit=2.4)
B('land', -150, 150, -0.3, 0, -120, 90, M['land'], 'ground')
# 앞마당(밝은 포장)과 길: 길은 왼쪽 아래에서 들어와 왼쪽 숲으로 휜다
poly('apron', [(-3.0, -12), (14, -12), (14, 9), (-1.0, 9), (-2.0, 2)], 0, 0.03, M['apron'], 'ground')
pts = []
for i in range(13):
    t = i / 12; z = 12 - t * 30; x = -6.5 - 9 * t * t; pts.append((x, z))
L = [(x - 3.2, -z) for x, z in pts]; Rr = [(x + 3.2, -z) for x, z in pts]
poly('road', L + Rr[::-1], 0, 0.02, M['road'], 'ground')
# 길가의 주황빛 마른 풀 (길 양쪽 띠)
bm = bmesh.new(); me = bpy.data.meshes.new('grassO')
for i in range(5200):
    t = R.random(); z = 12 - t * 30; x = -6.5 - 9 * t * t; side = -1 if i % 2 else 1
    if side > 0 and z > -3: x0 = x + 3.4 + R.random() * 1.0
    elif side > 0: continue
    else: x0 = x - 3.4 - R.random() * 2.2
    h = 0.4 + R.random() * 0.5; w = 0.02
    f = bm.faces.new([bm.verts.new((x0 - w, -z, 0)), bm.verts.new((x0 + w, -z, 0)), bm.verts.new((x0 + (R.random() - 0.5) * 0.2, -z, h))]); f.material_index = i % 2
bm.to_mesh(me); bm.free(); go = bpy.data.objects.new('grassO', me); col.objects.link(go); me.materials.append(M['grassO']); me.materials.append(M['grassO2']); go['grp'] = 'props'
# 붉은 주유기 셋: 앞에서 오른쪽 뒤로 비스듬히
PU = [(0.0, 1.2), (1.5, 0.5), (3.0, -0.2)]
dx, dz = 0.906, -0.423; px, pz = 0.423 * 0.55, 0.906 * 0.55
a0 = (PU[0][0] - dx * 0.7, PU[0][1] - dz * 0.7); a1 = (PU[2][0] + dx * 0.7, PU[2][1] + dz * 0.7)
Q('isle', [(a0[0] - px, 0.12, a0[1] - pz), (a0[0] + px, 0.12, a0[1] + pz), (a1[0] + px, 0.12, a1[1] + pz), (a1[0] - px, 0.12, a1[1] - pz)], M['isle'], 'props', 0.12)
for i, (x, z) in enumerate(PU):
    B(f'pump{i}', x - 0.3, x + 0.3, 0.14, 1.85, z - 0.25, z + 0.25, M['pump'], 'props', bevel=0.04); B(f'pumpT{i}', x - 0.33, x + 0.33, 1.85, 1.95, z - 0.28, z + 0.28, M['pumpD'], 'props')
    B(f'dial{i}', x - 0.2, x + 0.2, 1.2, 1.6, z + 0.25, z + 0.27, M['dial'], 'props'); CY(f'gst{i}', x, 1.95, z, 0.06, 0.08, M['pumpD'], 'props', seg=10)
    g_ = cyl(f'globe{i}', x, -z, 2.02, 2.58, 0.28, GLOBE, 'props', seg=28); g_.rotation_euler = (math.radians(90), 0, math.radians(-35)); g_.scale = (1, 1, 0.3)
    r_ = cyl(f'grim{i}', x, -z, 2.0, 2.6, 0.3, M['globeR'], 'props', seg=28); r_.rotation_euler = (math.radians(90), 0, math.radians(-35)); r_.scale = (1, 1, 0.22)
    CY(f'hose{i}', x - 0.34, 0.5, z, 0.03, 1.2, M['hose'], 'props', seg=8)
# 흰 판잣집 주유소: 붉은 지붕, 작은 탑, 불 켜진 창
SX0, SX1, SZ0, SZ1 = 6.2, 11.7, -4.5, 2.5
B('stn', SX0, SX1, 0, 3.1, SZ0, SZ1, M['white'], 'shell')
y = 0.3
while y < 3.1: B(f'cl{y:.2f}', SX0 - 0.02, SX0, y, y + 0.02, SZ0, SZ1, M['whiteS'], 'shell'); y += 0.18
B('stnB', SX0 - 0.02, SX1, 0, 0.3, SZ0, SZ1 + 0.02, M['trim'], 'shell'); B('cornice', SX0 - 0.3, SX1 + 0.3, 3.1, 3.35, SZ0 - 0.3, SZ1 + 0.3, M['whiteS'], 'shell')
Q('roofF', [(SX0 - 0.35, 3.35, SZ1 + 0.35), (SX1 + 0.35, 3.35, SZ1 + 0.35), ((SX0 + SX1) / 2 + 0.6, 4.6, (SZ0 + SZ1) / 2), ((SX0 + SX1) / 2 - 0.6, 4.6, (SZ0 + SZ1) / 2)], M['roofR'], 'shell', 0.06)
Q('roofL', [(SX0 - 0.35, 3.35, SZ0 - 0.35), (SX0 - 0.35, 3.35, SZ1 + 0.35), ((SX0 + SX1) / 2 - 0.6, 4.6, (SZ0 + SZ1) / 2)], M['roofR'], 'shell', 0.06)
Q('roofB', [(SX0 - 0.35, 3.35, SZ0 - 0.35), (SX1 + 0.35, 3.35, SZ0 - 0.35), ((SX0 + SX1) / 2 + 0.6, 4.6, (SZ0 + SZ1) / 2), ((SX0 + SX1) / 2 - 0.6, 4.6, (SZ0 + SZ1) / 2)], M['roofR'], 'shell', 0.06)
cx, cz = (SX0 + SX1) / 2, (SZ0 + SZ1) / 2
B('cup', cx - 0.5, cx + 0.5, 4.2, 5.2, cz - 0.5, cz + 0.5, M['white'], 'shell'); B('cupW', cx - 0.52, cx + 0.52, 4.5, 4.9, cz - 0.3, cz + 0.3, M['whiteS'], 'shell')
Q('cupR', [(cx - 0.7, 5.2, cz + 0.7), (cx + 0.7, 5.2, cz + 0.7), (cx, 6.0, cz)], M['roofR'], 'shell', 0.05); Q('cupR2', [(cx - 0.7, 5.2, cz - 0.7), (cx - 0.7, 5.2, cz + 0.7), (cx, 6.0, cz)], M['roofR'], 'shell', 0.05)
Q('cupR3', [(cx - 0.7, 5.2, cz - 0.7), (cx + 0.7, 5.2, cz - 0.7), (cx, 6.0, cz)], M['roofR'], 'shell', 0.05)
B('winA', SX0 - 0.04, SX0, 1.0, 2.4, -0.4, 1.1, WINL, 'shell'); B('door', SX0 - 0.04, SX0, 0.3, 2.5, -2.8, -1.8, WINL, 'shell'); B('winF', SX0 + 1.0, SX0 + 2.6, 1.0, 2.4, SZ1, SZ1 + 0.04, WINL, 'shell')
B('step', SX0 - 1.2, SX0, 0, 0.25, -3.6, 2.0, M['whiteS'], 'shell')
# 간판 기둥: 아래는 붉고 위는 희다, 팔에 흰 간판을 매달았다
CY('poleR', 4.6, 0, -3.2, 0.12, 1.0, M['poleR'], 'props', seg=12); CY('pole', 4.6, 1.0, -3.2, 0.09, 5.8, M['pole'], 'props', seg=12)
B('arm', 3.2, 4.6, 6.2, 6.28, -3.24, -3.16, M['trim'], 'props'); B('signB', 3.15, 4.35, 4.6, 5.9, -3.24, -3.16, M['signW'], 'props')
for i, (a, b, c_, d) in enumerate([(3.4, 4.1, 5.3, 5.5), (3.55, 3.95, 5.05, 5.3), (3.85, 4.25, 5.45, 5.7)]): B(f'hs{i}', a, b, c_, d, -3.15, -3.13, M['horse'], 'props')
text3d('mobil', 'Mobilgas', (3.3, 3.12, 4.75), 0.9, 0.2, M['horse'], 'props')
# 숲: 뒤를 가로막는 짙은 나무들, 오른쪽의 큰 나무
for i in range(70):
    x = -40 + R.random() * 70; z = -14 - R.random() * 24
    TREE(f'tr{i}', x, z, 3 + R.random() * 3, 9 + R.random() * 5, M[('t1', 't2', 't3', 't4')[i % 4]], M['trunk'])
for i in range(20):
    x = -30 + R.random() * 16; z = -2 - R.random() * 14
    TREE(f'tl{i}', x, z, 2.5 + R.random() * 2, 8 + R.random() * 4, M[('t1', 't2', 't3', 't4')[i % 4]], M['trunk'])
for i in range(8): TREE(f'trr{i}', 12 + R.random() * 8, -8 - R.random() * 8, 3 + R.random() * 2, 10 + R.random() * 3, M[('t2', 't4')[i % 2]], M['trunk'])
B('woods', -80, 80, 0, 10, -70, -40, M['t3'], 'far')

# 맨 앞 주유기 곁의 주인: 흰 셔츠, 짙은 조끼와 바지, 주유기를 향해 몸을 숙인다
f = human('keeper', (PU[0][0] - 0.65, -PU[0][1] + 0.25), math.radians(70), 'counter', fm(M['vest'], SKIN, M['hairG'], legs=M['pants']), dict(age=0.65, weight=0.5), floor=0.12, cloth_push=0.016, collar=True); collar('keeper', f, M['shirt'])

for i, (x, z) in enumerate(PU): point(f'pl{i}', x - 0.4, -(z + 0.6), 3.0, 120, (1.0, 0.94, 0.78), r=0.25)
point('station', SX0 - 1.5, -(cz), 3.2, 260, (1.0, 0.92, 0.72), r=0.3)
sun('dusk', (0.5, 0.6, -0.4), 0.8, (0.62, 0.68, 0.78), angle=12)
world((0.30, 0.34, 0.40), 0.7)
finish_scene('gas', (-2.4, -10.5, 1.6), (2.6, 1.0, 1.8), 46, close=((-2.0, -4.6, 1.5), (0.0, -1.2, 1.2), 38))
