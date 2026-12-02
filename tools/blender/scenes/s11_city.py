# 도시 (The City, 1927) — 지붕 위 높은 곳에서 내려다본 광장 모퉁이.
# 가운데: 앞 왼쪽 모퉁이가 둥글게 휜 맨사드 지붕의 회색빛 크림색 건물. 회색 슬레이트 지붕에 지붕창, 청록 탑 지붕, 가운데 층의 아치 창, 아래의 붉은 줄무늬 차양.
# 왼쪽: 곡선 잔디밭과 밝은 길의 광장, 걷는 사람들. 광장 뒤로 계단 달린 붉은 벽돌 연립이 길게 늘어섰다.
# 멀리: 낮고 어두운 도시와 붉은 벽돌 탑. 오른쪽: 창이 드문 흰 고층 벽, 작은 탑을 얹은 노란 건물. 아래: 갈색 지붕들과 굴뚝.
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(11)

C = dict(road='#c8c0a8', lawn='#5a8a78', path='#d8d2bc', cream='#cec6a8', creamD='#a8a088', band='#8a8674', slate='#5a6068', slateT='#4a5058', cupola='#5a8a8a', win='#1e2428', winA='#2a2c30',
         awnR='#c8503a', awnW='#ece4d4', red='#b8604a', redD='#8a4436', stoop='#9a5a48', far='#6a5a4c', farD='#4a4038', tower='#a8584a', towerD='#8a8078', white='#e6e4da', whiteD='#c8c6bc',
         yellow='#c8b050', yellowD='#a89040', roof='#9a6a4a', roofT='#b88a62', chim='#a87a50', suit='#2a2a2e', dress='#4a3a40', hat='#2a2430')
M = M_(C, dict(road='plaster', lawn='green', path='plaster', cream='plaster', creamD='plaster', red='brick', redD='brick', far='plaster', tower='brick', white='plaster', yellow='plaster', roof='plaster', slate='plaster'))
B('road', -200, 200, -0.3, 0, -200, 80, M['road'], 'ground')

# ---------- 왼쪽 광장: 곡선 잔디밭과 밝은 길 ----------
def lawn(name, cx, cz, rx, rz, a0, a1, ix=0.0):
    pts = [(cx + ix, -cz)] + [(cx + rx * math.cos(math.radians(a)), -(cz + rz * math.sin(math.radians(a)))) for a in range(a0, a1 + 1, 6)]
    poly(name, pts, 0.02, 0.12, M['lawn'], 'ground')
lawn('lawnA', -14, 10, -30, 14, 0, 90); lawn('lawnC', -50, 10, 22, 14, 0, 90); B('lawnB', -44, -16, 0.02, 0.1, -24, -8, M['lawn'], 'ground')
B('plazaE', -60, -10, 0, 0.04, -30, 30, M['path'], 'ground')

# ---------- 광장 뒤의 붉은 벽돌 연립 ----------
x = -70.0; i = 0
while x < -8:
    w = 6.0; h = 11 + (i % 2)
    block(f'row{i}', x, x + w, -44, -30, h, M['red' if i % 3 else 'redD'], 'z+', M['win'], M['redD'], 'shell', y0=2.2, fh=3.0, bay=1.6, ww=0.8, wh=1.6)
    for k in range(4): B(f'stp{i}{k}', x + 0.6, x + 1.8, 0, 1.6 - k * 0.4, -30 + k * 0.4, -29.6 + k * 0.4, M['stoop'], 'shell')
    x += w; i += 1
B('rowRoof', -70, -8, 11, 11.4, -44, -30, M['roofT'], 'far')
# 먼 도시와 붉은 탑
for i in range(30):
    x0 = -120 + R.random() * 230; z0 = -60 - R.random() * 100; w = 8 + R.random() * 16; d = 8 + R.random() * 14; h = 6 + R.random() * 10
    B(f'far{i}', x0, x0 + w, 0, h, z0 - d, z0, M['far' if i % 2 else 'farD'], 'far')
block('tower', -12, -2, -110, -100, 44, M['tower'], 'z+ x+', M['win'], M['towerD'], 'far', y0=3, fh=3.2, bay=2.2)
B('towerB', -2, 4, 0, 40, -110, -100, M['towerD'], 'far')

# ---------- 가운데: 둥근 모퉁이의 맨사드 지붕 건물 ----------
H = 15.0
B('mMain', -3, 9, 0, H, -8, 6, M['cream'], 'shell'); B('mSide', -7, -3, 0, H, -8, 2, M['cream'], 'shell'); CY('mBow', -3, 0, 2, 4.0, H, M['cream'], 'shell', seg=40)
for y in (5.0, 10.2): CY(f'bowBand{y}', -3, y, 2, 4.15, 0.35, M['creamD'], 'shell', seg=40); B(f'mBandF{y}', -3, 9.15, y, y + 0.35, 5.9, 6.15, M['creamD'], 'shell'); B(f'mBandS{y}', -7.15, -3, y, y + 0.35, -8, 2, M['creamD'], 'shell')
CY('bowBal', -3, H - 0.6, 2, 4.35, 0.6, M['band'], 'shell', seg=40); B('balF', -3, 9.3, H - 0.6, H, 5.9, 6.4, M['band'], 'shell')
# 둥근 모퉁이와 정면의 창: 가운데 층은 아치 창
for row, (y0, h) in enumerate([(1.0, 3.2), (5.8, 3.6), (11.0, 3.0)]):
    for k in range(5):
        a = math.radians(95 + k * 17); x = -3 + 4.02 * math.cos(a); z = 2 + 4.02 * math.sin(a)
        o = box(f'bw{row}{k}', x - 0.5, x + 0.5, -z - 0.03, -z + 0.03, y0, y0 + h, M['winA' if row == 1 else 'win'], 'shell'); o.rotation_euler = (0, 0, -a + math.pi)
        if row == 1: BL(f'bwa{row}{k}', x, y0 + h, z, 0.5, M['winA'], 'shell', 1, 0.6, 0.2)
    for k in range(4):
        x = -1 + k * 2.6; B(f'fw{row}{k}', x, x + 1.1, y0, y0 + h, 6.0, 6.04, M['winA' if row == 1 else 'win'], 'shell')
        if row == 1: BL(f'fwa{row}{k}', x + 0.55, y0 + h, 6.02, 0.55, M['winA'], 'shell', 1, 0.6, 0.2)
# 붉은 줄무늬 차양 (아래층 오른쪽 창)
for k in range(6): Q(f'awn{k}', [(5.2 + k * 0.22, 4.2, 6.05), (5.42 + k * 0.22, 4.2, 6.05), (5.42 + k * 0.22, 3.2, 7.1), (5.2 + k * 0.22, 3.2, 7.1)], M['awnR' if k % 2 else 'awnW'], 'shell', 0.02)
# 맨사드 지붕: 기울어진 슬레이트 면, 둥근 지붕창, 청록 탑 지붕
Q('mfF', [(-3, H, 6.3), (9.3, H, 6.3), (8.0, H + 4.5, 4.5), (-3, H + 4.5, 4.5)], M['slate'], 'shell', 0.1)
Q('mfS', [(-7.3, H, -8), (-7.3, H, 2), (-5.5, H + 4.5, 2), (-5.5, H + 4.5, -8)], M['slate'], 'shell', 0.1)
cyl('mfBow', -3, -2, H, H + 4.5, 4.3, M['slate'], 'shell', seg=40, r2=2.6)
B('mfTop', -5.5, 8.0, H + 4.5, H + 4.7, -8, 4.5, M['slateT'], 'shell')
for k in range(4):
    x = -0.6 + k * 2.6; B(f'dm{k}', x, x + 1.2, H + 0.6, H + 2.8, 5.0, 5.9, M['cream'], 'shell'); B(f'dmw{k}', x + 0.25, x + 0.95, H + 0.9, H + 2.4, 5.9, 5.94, M['win'], 'shell')
    BL(f'dmr{k}', x + 0.6, H + 2.8, 5.45, 0.7, M['creamD'], 'shell', 1, 0.5, 0.7)
for k in range(3): BL(f'ox{k}', -3 + 3.6 * math.cos(math.radians(100 + k * 25)), H + 2.0, 2 + 3.6 * math.sin(math.radians(100 + k * 25)), 0.4, M['creamD'], 'shell', 1, 1, 0.4)
for nm, (cx, cz) in (('cupA', (-3.4, 1.6)), ('cupB', (7.2, 3.2))):
    B(nm + 'b', cx - 1.0, cx + 1.0, H + 4.7, H + 5.6, cz - 1.0, cz + 1.0, M['slateT'], 'shell')
    Q(nm + '1', [(cx - 1.3, H + 5.6, cz + 1.3), (cx + 1.3, H + 5.6, cz + 1.3), (cx, H + 7.0, cz)], M['cupola'], 'shell', 0.05); Q(nm + '2', [(cx - 1.3, H + 5.6, cz - 1.3), (cx - 1.3, H + 5.6, cz + 1.3), (cx, H + 7.0, cz)], M['cupola'], 'shell', 0.05)
    Q(nm + '3', [(cx + 1.3, H + 5.6, cz - 1.3), (cx + 1.3, H + 5.6, cz + 1.3), (cx, H + 7.0, cz)], M['cupola'], 'shell', 0.05)
# 맨사드 건물 오른쪽 옆의 흰 벽면
B('mWall', 9, 10.5, 0, H + 3, -8, 6, M['whiteD'], 'shell')

# ---------- 오른쪽: 흰 고층 벽, 작은 탑의 노란 건물 ----------
block('white', 18, 30, -14, 6, 46, M['white'], 'z+ x-', M['win'], M['whiteD'], 'shell', y0=16, fh=4.5, bay=6.0, ww=0.9)
block('yellow', 11, 18, -2, 9, 10, M['yellow'], 'z+ x-', M['win'], M['yellowD'], 'shell', y0=1.5, fh=3.2, bay=2.4)
B('yTowerB', 12.5, 15.0, 10, 12.5, 2.0, 4.5, M['yellow'], 'shell'); Q('yT1', [(12.2, 12.5, 4.8), (15.3, 12.5, 4.8), (13.75, 14, 3.25)], M['yellowD'], 'shell', 0.05); Q('yT2', [(12.2, 12.5, 1.7), (12.2, 12.5, 4.8), (13.75, 14, 3.25)], M['yellowD'], 'shell', 0.05)

# ---------- 아래 앞: 갈색 지붕들과 굴뚝 ----------
for i, (x0, x1, z0, z1, h) in enumerate([(-28, -14, 16, 30, 9.5), (-14, -2, 20, 32, 8.5), (6, 22, 14, 30, 10.0)]):
    B(f'fr{i}', x0, x1, 0, h, z0, z1, M['roof'], 'shell'); B(f'frT{i}', x0, x1, h, h + 0.3, z0, z1, M['roofT'], 'shell')
for i, (x, z, h) in enumerate([(-20, 18, 9.5), (-8, 22, 8.5), (10, 16, 10.0), (18, 20, 10.0)]): B(f'fch{i}', x, x + 1.2, h, h + 1.8, z, z + 1.0, M['chim'], 'shell')
B('perch', -12, 12, 23.6, 24, 34, 42, M['roof'], 'far')            # 내려다보는 높은 자리

# 광장을 걷는 사람들
a = human('walkA', (-24.0, 2.0), math.radians(-60), 'stand', fm(M['suit']), dict(age=0.5), floor=0.04, cloth_push=0.02, collar=True); fedora('walkA', a, M['hat']); a['obj'].visible_shadow = False
b = human('walkB', (-34.0, -6.0), math.radians(120), 'stand', fm(M['dress'], SKINW, HAIRD, FACE['lipW']), dict(gender=0.0, age=0.45), floor=0.04, skirt=True, cloth_push=0.016); cloche('walkB', b, M['hat']); b['obj'].visible_shadow = False

sun('sun', (0.45, -0.5, -0.74), 3.6, (1.0, 0.95, 0.86), angle=1.5)
world((0.70, 0.70, 0.68), 0.9)
finish_scene('city', (-11, -34, 26), (1, 4, 5), 50)
