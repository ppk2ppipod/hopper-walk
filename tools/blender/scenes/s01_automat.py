# 오토맷 (Automat, 1927) — 밤의 간이식당. 화면 대부분을 차지한 검은 창에 천장의 사발 모양 등이 두 줄로 비쳐 오른쪽 위로 멀어진다.
# 가운데 오른쪽: 흰 대리석 둥근 탁자에 초록 외투(갈색 털 소맷부리·깃)와 노란 클로슈(눈썹까지 푹 눌러씀)의 여인이 장갑 낀 손으로 찻잔을 들고 내려다본다.
# 탁자 앞 왼쪽에는 등을 보인 빈 나무 의자, 창턱에는 받침 달린 과일 그릇, 왼쪽에는 놋쇠 손잡이의 문과 푸른 회색 벽, 그 아래 금빛 방열기,
# 오른쪽 끝에는 놋쇠빛 곡목 의자. 창 아래 벽은 연한 크림색, 바닥은 밝은 회백색, 붉은 걸레받이.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(floor='#d8dad6', base='#a8402c', wallLow='#d6c8a8', sill='#c8b890', pane='#0e1420', frame='#3a3226', ceil='#d8cfa6', side='#5a6a78', sideL='#8a9aa8', doorF='#2a2a2a', doorG='#3a4656',
         brass='#c8a048', marble='#e8e8e2', dark='#2a2018', chair='#3a2a1e', rad='#c8a050', bowl='#c0c8c8', fr1='#c8402a', fr2='#e08030', bent='#c8a040',
         coat='#2f7a64', fur='#5a3a24', hatY='#d8b060', hairB='#4a2e1e', stock='#d8b8a0', glove='#3a2a22', cup='#f0eee4')
M = M_(C, dict(floor='plaster', wallLow='plaster', sill='wood', ceil='plaster', side='plaster', chair='wood', dark='wood', coat='green', marble='plaster'))
REFL = mat('refl', '#f4eedc', vary=0.03, emit=2.6); REFLD = mat('reflD', '#d8d2c0', vary=0.03, emit=1.6)

WZ = -3.0                                    # 창 벽
B('floor', -3.4, 5.5, -0.1, 0, WZ, 3.4, M['floor'], 'ground'); B('ceil', -3.4, 5.5, 3.7, 3.8, WZ, 3.4, M['ceil'], 'interior')
# 창 벽: 아래 크림색 벽과 붉은 걸레받이, 창턱, 화면을 채운 검은 창
B('wallLow', -2.0, 5.5, 0, 0.85, WZ - 0.1, WZ, M['wallLow'], 'interior'); B('base', -2.0, 5.5, 0, 0.12, WZ, WZ + 0.02, M['base'], 'interior')
B('sill', -2.0, 5.5, 0.85, 0.95, WZ, WZ + 0.28, M['sill'], 'interior')
B('pane', -2.0, 5.5, 0.95, 3.7, WZ - 0.1, WZ, M['pane'], 'interior'); B('frameL', -2.06, -1.96, 0.95, 3.7, WZ, WZ + 0.06, M['frame'], 'interior')
# 창에 비친 천장 등: 사발 모양이 두 줄로 오른쪽 위를 향해 작아지며 멀어진다
for i in range(9):
    f = i / 8
    BL(f'rA{i}', -1.6 + 3.1 * f, 3.35 - 0.85 * f, WZ + 0.005, 0.32 - 0.2 * f, REFL if i < 6 else REFLD, 'interior', 1.0, 0.36, 0.05)
    BL(f'rB{i}', 1.75 + 0.8 * f, 3.6 - 0.95 * f, WZ + 0.005, 0.3 - 0.19 * f, REFL if i < 5 else REFLD, 'interior', 1.0, 0.36, 0.05)
# 왼쪽: 푸른 회색 벽 조각, 놋쇠 손잡이의 문
B('sideW', -2.6, -1.96, 0, 3.7, WZ - 0.1, WZ + 0.1, M['side'], 'interior'); B('sideStrip', -2.1, -1.98, 0.9, 3.7, WZ + 0.1, WZ + 0.16, M['sideL'], 'interior')
B('doorF', -3.4, -2.6, 0, 3.7, WZ - 0.1, WZ + 0.3, M['doorF'], 'interior'); B('doorG', -3.3, -2.7, 0.9, 3.2, WZ + 0.3, WZ + 0.32, M['doorG'], 'interior')
for y in (1.25, 1.55): CY(f'bar{y}', -2.95, y, WZ + 0.42, 0.025, 0.02, M['brass'], 'props', seg=8); B(f'barH{y}', -3.3, -2.6, y - 0.02, y + 0.02, WZ + 0.4, WZ + 0.44, M['brass'], 'props')
# 금빛 방열기
for i in range(8): B(f'rad{i}', -1.85 + i * 0.09, -1.79 + i * 0.09, 0.08, 0.72, WZ + 0.08, WZ + 0.3, M['rad'], 'props', bevel=0.012)
B('radT', -1.88, -1.12, 0.72, 0.75, WZ + 0.07, WZ + 0.31, M['rad'], 'props')
# 창턱의 받침 달린 과일 그릇
CY('bowlS', -0.25, 0.95, WZ + 0.15, 0.03, 0.18, M['bowl'], 'props', seg=10); CY('bowlF', -0.25, 0.95, WZ + 0.15, 0.08, 0.02, M['bowl'], 'props', seg=14)
BL('bowl', -0.25, 1.17, WZ + 0.15, 0.17, M['bowl'], 'props', 1, 0.45, 1)
for i, (dx, dz, m) in enumerate([(-0.07, 0.0, 'fr1'), (0.07, 0.02, 'fr2'), (0.0, -0.06, 'fr1'), (-0.02, 0.07, 'fr2'), (0.05, -0.05, 'fr1')]): BL(f'fruit{i}', -0.25 + dx, 1.26 + (0.05 if i == 4 else 0), WZ + 0.15 + dz, 0.065, M[m], 'props')
# 흰 대리석 둥근 탁자
TX, TZ = 0.3, -0.85
CY('tableT', TX, 0.73, TZ, 0.78, 0.05, M['marble'], 'props', seg=48); CY('tableE', TX, 0.69, TZ, 0.72, 0.04, M['dark'], 'props', seg=48)
CY('tableP', TX, 0.05, TZ, 0.06, 0.64, M['dark'], 'props', seg=12); CY('tableF', TX, 0, TZ, 0.32, 0.05, M['dark'], 'props', seg=24)
CY('saucer', TX + 0.22, 0.78, TZ + 0.05, 0.08, 0.012, M['cup'], 'props', seg=20); CY('cup', TX + 0.22, 0.79, TZ + 0.05, 0.042, 0.07, M['cup'], 'props', seg=16)
CY('plate', TX - 0.25, 0.78, TZ + 0.25, 0.1, 0.012, M['cup'], 'props', seg=20)
# 앞 왼쪽의 빈 나무 의자: 등을 보이며 탁자를 향한다
def chairW(name, x, z, deg, m):
    o = [box(name + 's', x - 0.22, x + 0.22, -z - 0.22, -z + 0.22, 0.44, 0.49, m, 'props', bevel=0.01)]
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(box(name + f'l{sx}{sy}', x + sx * 0.19 - 0.022, x + sx * 0.19 + 0.022, -z + sy * 0.19 - 0.022, -z + sy * 0.19 + 0.022, 0, 0.44 if sy < 0 else 1.0, m, 'props'))
    o.append(box(name + 'b1', x - 0.22, x + 0.22, -z + 0.17, -z + 0.22, 0.78, 1.0, m, 'props', bevel=0.01))
    for k in range(3): o.append(box(name + f'sl{k}', x - 0.12 + k * 0.1, x - 0.09 + k * 0.1, -z + 0.18, -z + 0.21, 0.49, 0.78, m, 'props'))
    rot_z(o, (x, -z), deg)
chairW('chE', -0.25, 0.05, 180 + 20, M['chair'])
chairW('chL', TX + 0.05, -1.82, 0, M['chair'])
# 오른쪽 끝의 놋쇠빛 곡목 의자
CY('bentS', 2.25, 0.46, -0.6, 0.24, 0.05, M['bent'], 'props', seg=20)
for a in range(6): CY(f'bentB{a}', 2.25 + 0.22 * math.cos(math.radians(60 + a * 12)), 0.5, -0.6 - 0.22 * math.sin(math.radians(60 + a * 12)), 0.025, 0.5, M['bent'], 'props', seg=8)
ring = cyl('bentR', 2.25, 0.6, 0.98, 1.02, 0.25, M['bent'], 'props', seg=24)
for sx in (-1, 1):
    for sz in (-1, 1): CY(f'bentL{sx}{sz}', 2.25 + sx * 0.17, 0, -0.6 + sz * 0.17, 0.022, 0.46, M['bent'], 'props', seg=8)

# 여인: 초록 외투, 갈색 털 깃·소맷부리, 노란 클로슈, 장갑 낀 손으로 찻잔을 든다
FM = fm(M['coat'], SKINW, M['hairB'], FACE['lipW'], legs=M['stock'])
f = human('lady', (TX + 0.05, -(TZ - 0.9)), math.radians(-8), 'teacup', FM, dict(gender=0.0, age=0.4, weight=0.45), seat=0.47, cloth_push=0.028, skirt=True)
fur = [ball('lady_fur', 0, 0, 0.0, 1.0, M['fur'], 'fig', 0.12, 0.12, 0.05)]; mpfb_fig.place(fur, f['neck'] + f['neckdir'] * -0.005, f['neckdir']); mpfb_fig.attach(f, fur, 'neck01')
cloche_low('lady', f, M['hatY'])
long_hair('lady', f, M['hairB'], parts=((-0.13, 0.03, 0.085),))

# 빛: 천장의 등 두 줄 (창에 비친 것과 같은 자리), 따뜻하게
for i in range(3):
    for j, x in enumerate((-1.0, 1.4)): point(f'pl{i}{j}', x, -(1.5 - i * 1.6), 3.4, 70, (1.0, 0.94, 0.78), r=0.25)
area('ceilA', 0.3, 0.0, 3.65, 4.0, 4.0, 260, (1.0, 0.95, 0.82))
world((0.02, 0.02, 0.02))
finish_scene('automat', (-0.3, -1.5, 1.22), (0.75, 1.6, 1.2), 44, close=((0.3, -0.7, 1.2), (0.35, 1.75, 1.1), 30))
