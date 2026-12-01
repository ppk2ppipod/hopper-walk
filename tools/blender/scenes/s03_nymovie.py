# 뉴욕의 영화관 (New York Movie, 1939) — 가운데 큰 기둥이 화면을 둘로 가른다.
# 왼쪽: 어두운 객석. 앞쪽의 붉은 벨벳 의자 등받이와 놋쇠 난간, 멀리 앉은 관객 둘(남자, 모자 쓴 여인), 왼쪽 끝의 푸르스름한 흑백 화면,
#       위쪽에는 층층이 내다 붙은 발코니의 밑면과 그 아래 달린 붉은 둥근 등.
# 기둥: 짙은 갈색, 왼쪽 면에 금빛 초록 덩굴 조각이 길게 감아 오른다. 아래는 둥근 받침.
# 오른쪽: 밝은 복도. 살구빛 벽, 붉은 벨벳 커튼이 걸린 문간 너머로 위로 오르는 계단, 크림색 징두리 벽판, 푸른 회색 무늬 양탄자.
#        오른쪽 벽의 붉은 갓 세 개짜리 벽등 아래, 남색 제복(바지에 붉은 줄)의 금발 안내원이 벽에 기대 턱을 괴고 고개를 숙였다.
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(3)

C = dict(carpetB='#3c4a58', carpetD='#2a3440', floorA='#2a1c1a', ceilA='#1c1414', wallA='#2c2220', colm='#3a2c22', colmL='#4a3a2a', vine='#7e7c40', vineD='#4e5028', plinth='#4a3c2c',
         seat='#7a1a1e', seatD='#5a1216', brass='#b08a3a', scrF='#2a2420', stage='#3a2c24', balc='#5a5a44', balcD='#3c3a2e', balcU='#6a4a34',
         foyer='#b89270', foyerS='#a88464', wains='#e2dcc6', wainsT='#cfc7ae', ceilF='#d8b48a', cur='#a82a22', curD='#7a1c18', stair='#4a5a6a', stairT='#6a7a88', door='#c8946a',
         uni='#22305a', stripe='#a82a22', blond='#d8bc7a', suit='#1e1e22', hatD='#2a2228', dress='#2a2430')
M = M_(C, dict(carpetB='plaster', floorA='plaster', wallA='plaster', colm='wood', colmL='wood', plinth='wood', foyer='plaster', foyerS='plaster', wains='plaster', ceilF='plaster', cur='plaster', curD='plaster', balc='plaster', balcU='plaster'))
SCR = mat('screen', '#9aaab4', vary=0.25, scale=1.0, emit=1.2); SCRC = mat('screenC', '#d8dee0', vary=0.15, scale=2.0, emit=1.6)
LAMPR = mat('lampR', '#e0583a', vary=0.05, emit=3.5); SHADE = mat('shadeR', '#e05a6a', vary=0.05, emit=3.0); BULB = mat('bulb', '#fff0c8', vary=0.0, emit=6.0)

# ---------- 객석 쪽 (x < -0.6) ----------
B('floorA', -14, -0.6, -0.1, 0, -16, 4, M['floorA'], 'ground'); B('ceilA', -14, -0.6, 7.4, 7.5, -16, 4, M['ceilA'], 'interior')
B('wallAL', -14.2, -14, 0, 7.4, -16, 4, M['wallA'], 'interior'); B('wallAF', -14, -0.6, 0, 7.4, -16.2, -16, M['wallA'], 'interior')
# 화면: 왼쪽 끝, 흐린 하늘이 비치는 흑백 영화
B('scr', -13.9, -8.0, 2.0, 6.0, -15.98, -15.9, SCR, 'interior')
for i in range(7): BL(f'cloud{i}', -13.4 + i * 0.75, 4.2 + R.random() * 1.3, -15.88, 0.5 + R.random() * 0.4, SCRC, 'interior', 1.3, 0.55, 0.05)
B('scrF', -14, -6.0, 6.0, 7.4, -15.9, -15.6, M['scrF'], 'shell'); B('scrF2', -8.0, -6.0, 0, 7.4, -15.9, -15.6, M['scrF'], 'shell'); B('stage', -14, -6.0, 0, 1.5, -15.9, -14.6, M['stage'], 'shell')
# 붉은 벨벳 의자 줄: 앞쪽(보는 사람 가까이)일수록 크게 보인다
def seat(name, x, z):
    B(name + 'c', x - 0.28, x + 0.28, 0.38, 0.52, z - 0.25, z + 0.2, M['seatD'], 'props', bevel=0.05)
    B(name + 'b', x - 0.3, x + 0.3, 0.38, 1.05, z + 0.2, z + 0.36, M['seat'], 'props', bevel=0.08)
z = -13.0; r = 0
while z < 2.4:
    x = -12.6
    while x < -1.4: seat(f's{r}_{x:.1f}', x, z); x += 0.68
    z += 1.0; r += 1
# 맨 앞(보는 사람 쪽) 난간과 그 너머 의자 등받이 몇 개
for i, x in enumerate((-0.25, 0.75, 1.75)): CY(f'railP{i}', x, 0, 2.2 - i * 0.3, 0.035, 0.95, M['brass'], 'props', seg=10)
Q('rail', [(-0.25, 0.93, 2.22), (1.75, 0.93, 1.62), (1.75, 0.98, 1.62), (-0.25, 0.98, 2.22)], M['brass'], 'props', 0.05)
# 위쪽 발코니: 왼쪽 벽을 따라 층층이 내다 붙은 둥근 밑면과 붉은 등
for i, (x, zz) in enumerate([(-2.6, -2.6), (-4.4, -6.2), (-6.2, -9.8)]):
    B(f'bal{i}', x - 1.6, x + 1.2, 5.1, 6.3, zz - 1.2, zz + 1.2, M['balcD'], 'shell')
    CY(f'balF{i}', x, 5.25, zz, 1.45 - i * 0.1, 0.85, M['balc'], 'shell', seg=32); B(f'balU{i}', x - 1.3, x + 1.0, 5.08, 5.12, zz - 1.0, zz + 1.0, M['balcU'], 'shell')
    BL(f'balL{i}', x, 5.0, zz, 0.2, LAMPR, 'props', 1, 0.6, 1); point(f'balP{i}', x, -zz, 4.7, 30, (1.0, 0.55, 0.35), r=0.15)

# ---------- 가운데 기둥 ----------
B('col', -0.6, 0.7, 0, 7.4, -3.4, -2.2, M['colm'], 'shell'); CY('plinth', 0.05, 0, -2.8, 0.95, 1.25, M['plinth'], 'shell', seg=32)
# 기둥 왼쪽 면을 감아 오르는 덩굴 조각
for i in range(150):                                      # 잎 덩어리를 불규칙하게 겹쳐 쌓은 띠
    y = 1.25 + R.random() * 6.0; xx = -0.5 + R.random() * 0.42 + 0.08 * math.sin(y * 2.3)
    BL(f'vine{i}', xx, y, -2.17, 0.07 + R.random() * 0.07, M[('vine', 'vineD', 'vineD')[i % 3]], 'shell', 1.2 + R.random() * 0.6, 0.8 + R.random() * 0.5, 0.5)

# ---------- 오른쪽 복도 ----------
B('floorF', 0.7, 4.4, -0.1, 0, -6.2, 4, M['carpetB'], 'ground')
for i in range(40):
    x = 0.9 + R.random() * 3.3; zz = -6 + R.random() * 9.5; BL(f'cp{i}', x, 0.0, zz, 0.18 + R.random() * 0.15, M['carpetD'], 'ground', 1.4, 0.03, 0.8)
B('ceilF', 0.7, 4.4, 4.6, 4.7, -6.2, 4, M['ceilF'], 'interior'); B('aboveF', 0.7, 4.4, 4.7, 7.4, -6.3, -6.1, M['wallA'], 'interior')
# 뒷벽: 붉은 커튼이 걸린 문간과 그 너머 계단
B('backL', 0.7, 1.7, 0, 4.6, -6.3, -6.1, M['foyerS'], 'interior'); B('backR', 3.0, 4.4, 0, 4.6, -6.3, -6.1, M['foyerS'], 'interior'); B('backT', 1.7, 3.0, 3.7, 4.6, -6.3, -6.1, M['foyerS'], 'interior')
for side, (a, b) in enumerate([(1.7, 2.05), (2.65, 3.0)]):
    for j in range(4): B(f'cur{side}{j}', a + j * (b - a) / 4, a + (j + 1) * (b - a) / 4, 0, 3.7, -6.1 + 0.03 * (j % 2), -5.95 + 0.04 * (j % 2), M['cur' if j % 2 else 'curD'], 'interior', bevel=0.03)
for j in range(10): B(f'st{j}', 1.7, 3.0, j * 0.22, j * 0.22 + 0.22, -6.3 - (j + 1) * 0.3, -6.3 - j * 0.3, M['stair' if j % 2 else 'stairT'], 'interior')
B('stW', 1.6, 1.7, 0, 3.7, -9.6, -6.3, M['foyer'], 'interior'); B('stW2', 3.0, 3.1, 0, 3.7, -9.6, -6.3, M['foyer'], 'interior'); B('stC', 1.6, 3.1, 3.7, 3.8, -9.6, -6.3, M['foyer'], 'interior')
# 오른쪽 벽: 살구빛 위벽, 크림색 징두리 벽판, 붉은 갓 세 개의 벽등
B('wallR', 4.4, 4.6, 1.45, 4.6, -6.2, 4, M['foyer'], 'interior'); B('wainR', 4.38, 4.6, 0, 1.45, -6.2, 4, M['wains'], 'interior'); B('wainT', 4.32, 4.4, 1.4, 1.5, -6.2, 4, M['wainsT'], 'interior')
for i in range(5): B(f'wp{i}', 4.36, 4.38, 0.25, 1.2, -5.6 + i * 1.9, -4.4 + i * 1.9, M['wainsT'], 'interior')
B('wainB', 0.7, 1.7, 0, 1.45, -6.12, -6.08, M['wains'], 'interior'); B('wainB2', 3.0, 4.4, 0, 1.45, -6.12, -6.08, M['wains'], 'interior')
SZ = -2.6
B('scB', 4.3, 4.4, 2.2, 2.9, SZ - 0.12, SZ + 0.12, M['scrF'], 'props')
for j, dz in enumerate((-0.32, 0.0, 0.32)):
    B(f'scA{j}', 4.12, 4.3, 2.55, 2.62, SZ + dz - 0.03, SZ + dz + 0.03, M['scrF'], 'props')
    CY(f'scS{j}', 4.14, 2.75 + (0.08 if j == 1 else 0), SZ + dz, 0.11, 0.2, SHADE, 'props', seg=14, r2=0.08); BL(f'scBl{j}', 4.14, 2.7 + (0.08 if j == 1 else 0), SZ + dz, 0.04, BULB, 'props')
point('sconce', 3.9, -SZ, 2.75, 120, (1.0, 0.72, 0.55), r=0.25)

# ---------- 사람들 ----------
# 안내원: 벽등 아래 벽에 기대어 왼쪽(객석 쪽)을 향해 서서 턱을 괴고 고개를 숙였다
f = human('usher', (3.95, 2.2), math.radians(-70), 'think', fm(M['uni'], SKINW, M['blond'], FACE['lipW']), dict(gender=0.0, age=0.3, weight=0.4), floor=0.0, cloth_push=0.014, hair_push=0.022, collar=True)
long_hair('usher', f, M['blond'], parts=((-0.13, 0.03, 0.095), (-0.2, 0.04, 0.085))); collar('usher', f, M['stripe'])
# 관객 둘: 어둠 속의 뒷모습 (남자, 모자 쓴 여인)
a = human('aud1', (-4.6, 5.0), math.pi, 'lap', fm(M['suit']), dict(age=0.6), seat=0.5, cloth_push=0.02, collar=True); collar('aud1', a)
b = human('aud2', (-3.25, 6.0), math.pi, 'lap', fm(M['dress'], SKINW, HAIRD, FACE['lipW']), dict(gender=0.0, age=0.5), seat=0.5, skirt=True, cloth_push=0.014); cloche('aud2', b, M['hatD'])

# 빛: 복도 천장의 따뜻한 등, 화면 빛, 객석의 아주 옅은 빛
area('foyerL', 2.6, 1.0, 4.55, 3.0, 5.0, 330, (1.0, 0.9, 0.76))
area('scrL', -10, 14.6, 4.0, 7.0, 4.0, 200, (0.75, 0.82, 0.9), rot=(-90, 0, 0))
world((0.012, 0.010, 0.010))
finish_scene('nymovie', (0.5, -3.9, 1.6), (-0.4, 6.0, 2.2), 56, close=((2.4, -0.4, 1.5), (3.95, 2.2, 1.45), 34))
