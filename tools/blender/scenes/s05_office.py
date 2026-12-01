# 뉴욕의 사무실 (Office at Night, 1940) — 높은 곳에서 비스듬히 내려다본 밤의 사무실. 크림색 벽, 초록 양탄자.
# 왼쪽 벽: 젖빛 유리를 끼운 짙은 마호가니 칸막이와 문, 그 옆 붉은 갈색 나무 의자(우산이 걸렸다).
# 가운데 왼쪽: 몸에 붙는 푸른 원피스(흰 깃)의 여인이 높은 어두운 서류함 서랍에 손을 넣은 채 고개를 숙여 남자 쪽을 본다.
# 가운데 오른쪽: 마호가니 큰 책상에서 서류를 읽는 회갈색 양복의 남자. 책상 위에 초록 갓의 놋쇠 등, 검은 전화기, 서류.
# 오른쪽 벽: 크림색 차양을 반쯤 내린 창, 아래 창은 열려 밤이 보인다. 왼쪽 아래 모서리에 타자기 책상, 바닥에 떨어진 종이 한 장.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(wall='#ece4c4', wallS='#e2d8b4', ceil='#f2ecd2', carpet='#3e6a4a', mahog='#6a2a1c', mahogD='#4a1c14', frost='#b4bca8', frostD='#5a6a5a', cab='#3a3e34', cabD='#2a2c26',
         chair='#6a2a20', brass='#c8a850', green='#2e6a3a', phone='#121212', paper='#eeeae0', frame='#f2efe4', shade='#e0d2a0', night='#1a2224', typew='#141414', keys='#2a2a2a',
         dress='#4a6a8c', hairW='#241812', suit='#8a7a62', hairM='#c8a060', umb='#2a2420')
M = M_(C, dict(wall='plaster', wallS='plaster', ceil='plaster', carpet='green', mahog='wood', mahogD='wood', chair='wood', cab='plaster'))
LAMPG = mat('lampG', '#3a8a4a', vary=0.03, emit=0.6); WHITE = mat('collarW', '#f2f0ea', vary=0.0)

X0, X1, Z0, Z1, H = -3.6, 3.6, -3.6, 2.6, 4.2
B('floor', X0, X1, -0.1, 0, Z0, Z1, M['carpet'], 'ground'); B('ceil', X0, X1, H, H + 0.1, Z0, Z1, M['ceil'], 'interior')
B('back', X0, X1, 0, H, Z0 - 0.15, Z0, M['wall'], 'interior')
# 왼쪽 벽: 위쪽은 크림색 벽에 높은 어두운 창, 아래는 마호가니 칸막이와 젖빛 유리 문
B('leftW', X0 - 0.15, X0, 0, H, Z0, Z1, M['wallS'], 'interior'); B('leftWin', X0 + 0.0, X0 + 0.02, 3.1, H - 0.1, -3.2, -1.6, M['frostD'], 'interior')
B('part', X0, X0 + 0.25, 0, 3.0, -3.4, 1.8, M['mahog'], 'props'); B('partT', X0, X0 + 0.4, 2.95, 3.15, -3.5, 1.9, M['mahogD'], 'props')
for i, (a, b) in enumerate([(-3.2, -2.0), (-1.7, -0.5), (-0.2, 1.0)]):
    B(f'pg{i}', X0 + 0.25, X0 + 0.28, 1.25, 2.75, a + 0.12, b - 0.12, M['frost'], 'props'); B(f'pp{i}', X0 + 0.25, X0 + 0.3, 0.2, 1.05, a + 0.12, b - 0.12, M['mahogD'], 'props')
    B(f'pr{i}', X0 + 0.25, X0 + 0.32, 0, 3.0, b - 0.06, b + 0.06, M['mahogD'], 'props')
# 붉은 갈색 나무 의자와 우산
def chairW(name, x, z, deg):
    o = [box(name + 's', x - 0.25, x + 0.25, -z - 0.25, -z + 0.25, 0.44, 0.5, M['chair'], 'props', bevel=0.02)]
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(box(name + f'l{sx}{sy}', x + sx * 0.22 - 0.025, x + sx * 0.22 + 0.025, -z + sy * 0.22 - 0.025, -z + sy * 0.22 + 0.025, 0, 0.44, M['chair'], 'props'))
        o.append(box(name + f'a{sx}', x + sx * 0.24 - 0.025, x + sx * 0.24 + 0.025, -z - 0.22, -z + 0.25, 0.5, 0.75, M['chair'], 'props'))
    o.append(box(name + 'b', x - 0.25, x + 0.25, -z + 0.22, -z + 0.27, 0.5, 1.0, M['chair'], 'props', bevel=0.02))
    rot_z(o, (x, -z), deg)
chairW('chL', -2.85, -2.3, 90)
CY('umb', -2.6, 0.0, -2.55, 0.03, 0.85, M['umb'], 'props', seg=8)
# 서류함: 뒷벽에 붙은 높고 어두운 함, 맨 위 서랍이 열려 있다
B('cab', -0.95, -0.3, 0, 1.62, Z0 + 0.05, Z0 + 0.75, M['cab'], 'props')
for j in range(4): B(f'drw{j}', -0.93, -0.32, 0.08 + j * 0.38, 0.42 + j * 0.38, Z0 + 0.75, Z0 + 0.77, M['cabD'], 'props'); B(f'hdl{j}', -0.68, -0.58, 0.34 + j * 0.38, 0.38 + j * 0.38, Z0 + 0.77, Z0 + 0.8, M['brass'], 'props')
B('drwOpen', -0.9, -0.35, 1.18, 1.5, Z0 + 0.75, Z0 + 1.2, M['cabD'], 'props'); B('files', -0.85, -0.4, 1.22, 1.52, Z0 + 0.8, Z0 + 1.1, M['paper'], 'props')
# 큰 책상과 그 위의 등·전화·서류
DX0, DX1, DZ0, DZ1 = 0.2, 2.2, -1.95, -0.9
B('desk', DX0, DX1, 0.74, 0.8, DZ0, DZ1, M['mahog'], 'props', bevel=0.01)
B('pedL', DX0 + 0.05, DX0 + 0.6, 0, 0.74, DZ0 + 0.05, DZ1 - 0.05, M['mahogD'], 'props'); B('pedR', DX1 - 0.6, DX1 - 0.05, 0, 0.74, DZ0 + 0.05, DZ1 - 0.05, M['mahogD'], 'props')
for j in range(3): B(f'dd{j}', DX1 - 0.56, DX1 - 0.09, 0.08 + j * 0.22, 0.26 + j * 0.22, DZ1 - 0.06, DZ1 - 0.04, M['mahog'], 'props')
B('blotter', 0.6, 1.6, 0.8, 0.81, -1.75, -1.1, M['frost'], 'props'); B('pap1', 0.35, 0.85, 0.81, 0.82, -1.7, -1.3, M['paper'], 'props'); B('pap2', 1.75, 2.1, 0.81, 0.83, -1.25, -1.0, M['paper'], 'props')
CY('lampB', 1.0, 0.8, -1.15, 0.09, 0.03, M['brass'], 'props', seg=16); CY('lampS', 1.0, 0.83, -1.15, 0.018, 0.32, M['brass'], 'props', seg=8)
B('lampH', 0.8, 1.2, 1.12, 1.24, -1.22, -1.08, LAMPG, 'props', bevel=0.04)
CY('phB', 1.9, 0.8, -1.65, 0.1, 0.06, M['phone'], 'props', seg=14); B('phH', 1.8, 2.0, 0.92, 0.97, -1.68, -1.62, M['phone'], 'props')
B('floorPaper', -0.1, 0.25, 0.0, 0.006, -0.75, -0.5, M['paper'], 'props')
chairW('chM', 1.2, -2.45, 0)
# 오른쪽 벽: 차양을 반쯤 내린 창, 아래 창은 열려 밤이 보인다
B('rightW', X1, X1 + 0.15, 0, H, Z0, Z1, M['wallS'], 'interior')
B('winOut', X1 - 0.01, X1, 0.95, 3.4, -1.6, 0.4, M['night'], 'interior')
for nm, a, b, y0, y1 in (('wf0', -1.7, -1.6, 0.85, 3.5), ('wf1', 0.4, 0.5, 0.85, 3.5), ('wf2', -1.7, 0.5, 3.4, 3.5), ('wf3', -1.7, 0.5, 0.85, 0.95)):
    B(nm, X1 - 0.12, X1, y0, y1, a, b, M['frame'], 'interior')
B('shade', X1 - 0.08, X1 - 0.05, 2.1, 3.4, -1.6, 0.4, M['shade'], 'interior'); B('sash', X1 - 0.1, X1 - 0.06, 1.95, 2.12, -1.6, 0.4, M['frame'], 'interior')
B('sill', X1 - 0.3, X1, 0.85, 0.92, -1.75, 0.6, M['frame'], 'interior')
# 왼쪽 아래 모서리: 타자기 책상
B('tdesk', -3.5, -2.3, 0.66, 0.72, 0.9, 2.2, M['mahog'], 'props'); B('tdeskB', -3.45, -2.35, 0, 0.66, 0.95, 2.15, M['mahogD'], 'props')
B('typeB', -3.2, -2.7, 0.72, 0.86, 1.3, 1.7, M['typew'], 'props', bevel=0.03); B('typeK', -3.2, -2.7, 0.72, 0.8, 1.7, 1.85, M['keys'], 'props'); CY('typeR', -2.95, 0.88, 1.32, 0.05, 0.02, M['typew'], 'props', seg=10)
B('tpap', -2.65, -2.35, 0.72, 0.73, 1.75, 2.05, M['paper'], 'props')

# 여인: 서류함 앞에 서서 오른손을 서랍에 넣고 고개를 숙여 남자 쪽을 본다
w = human('woman', (-1.18, 2.42), math.radians(30), 'file', fm(M['dress'], SKINW, M['hairW'], FACE['lipW'], legs=SKINW), dict(gender=0.0, age=0.35, weight=0.55, cupsize=0.6), floor=0.0, skirt=True, sleeves='short', cloth_push=0.012, hair_push=0.02, collar=True, look=20)
bun('woman', w, M['hairW']); collar('woman', w, WHITE)
# 남자: 책상 뒤에 앉아 서류를 읽는다
m = human('boss', (1.2, 2.35), 0.0, 'read', fm(M['suit'], SKIN, M['hairM']), dict(age=0.4, weight=0.5), seat=0.5, cloth_push=0.018, collar=True); collar('boss', m)
pp = [box('bossPaper', -0.16, 0.16, -0.004, 0.004, -0.11, 0.11, M['paper'], 'fig')]; c = m['neck'] + m['front'] * 0.4; pp[0].location = (c.x, c.y, 0.98); pp[0].rotation_euler = (math.radians(30), 0, 0); mpfb_fig.attach(m, pp, 'spine03')

# 빛: 천장의 밝은 등, 책상 등, 창밖의 옅은 밤빛
area('ceilL', 0.0, 0.6, H - 0.05, 5.0, 4.0, 650, (1.0, 0.97, 0.88))
point('desk', 1.0, 1.15, 1.05, 40, (1.0, 0.95, 0.75), r=0.1)
world((0.03, 0.03, 0.03))
finish_scene('office', (1.0, -3.2, 3.6), (-0.2, 1.8, 0.8), 52, close=((0.4, -0.6, 2.6), (0.2, 2.0, 1.2), 40))
