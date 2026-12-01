# 오토맷 (Automat, 1927) — 밤의 간이식당, 검은 창 아래 홀로 찻잔을 내려다보는 여인
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(wall='#a8915a', wallL='#9a8552', floor='#5e4a33', ceil='#d8cfa6', sill='#6c5a36', pane='#06080a', marble='#dedacd', wood='#3f2617', dark='#2e241c',
         cup='#eeebdd', rad='#4e493f', door='#7a6038', brass='#c9a04c', coat='#3f6a48', fur='#4a3524', hatY='#d6b44a', stock='#c4a184', bowl='#b9a468',
         fr1='#b9422e', fr2='#c9973a', hairB='#3a271c')
M = M_(C, dict(wall='plaster', wallL='plaster', ceil='plaster', floor='wood', sill='wood', wood='wood', dark='wood', door='wood', marble='plaster', coat='green'))
GLOW = mat('glow', '#f0e2a4', vary=0.0, emit=4.0); DOT = mat('dot', '#e9dc98', vary=0.0, emit=2.2)

# 방: 창 벽은 y=5, 보는 사람은 y<0 쪽
box('floor', -5.2, 5.2, -3.6, 5.0, -0.1, 0.0, M['floor'], 'ground')
box('ceil', -5.2, 5.2, -3.6, 5.0, 3.7, 3.8, M['ceil'], 'interior')
box('wallB', -5.2, 5.2, 5.0, 5.2, 0, 3.7, M['wall'], 'interior'); box('wallF', -5.2, 5.2, -3.8, -3.6, 0, 3.7, M['wallL'], 'interior')
box('wallL', -5.4, -5.2, -3.6, 5.0, 0, 3.7, M['wallL'], 'interior'); box('wallR', 5.2, 5.4, -3.6, 5.0, 0, 3.7, M['wall'], 'interior')
# 검은 창과 창턱·창틀
box('pane', -4.8, 4.8, 4.96, 5.0, 1.02, 3.5, M['pane'], 'interior')
box('sill', -4.95, 4.95, 4.72, 5.0, 0.9, 1.02, M['sill'], 'shell'); box('head', -4.95, 4.95, 4.92, 5.0, 3.5, 3.62, M['sill'], 'shell')
for i, x in enumerate((-4.9, 4.82)): box(f'jamb{i}', x, x + 0.08, 4.92, 5.0, 1.02, 3.5, M['sill'], 'shell')
# 창에 비친 두 줄의 등: 멀어질수록 작아지고 가운데로 모인다
for i in range(7):
    f = i / 6
    for j, (xa, xb, za, zb) in enumerate([(1.5, -0.7, 3.32, 2.62), (3.1, 0.1, 3.28, 2.58)]):
        ball(f'dot{i}_{j}', xa + (xb - xa) * f, 4.955, za + (zb - za) * f, 0.11 - f * 0.065, DOT, 'interior', 1, 0.12, 1)
# 천장의 등
for i, x in enumerate((-2.6, 0.2, 3.0)):
    for j, y in enumerate((3.2, 0.6, -2.0)):
        ball(f'lamp{i}{j}', x, y, 3.6, 0.17, GLOW, 'interior', 1, 1, 0.55); cyl(f'lampB{i}{j}', x, y, 3.66, 3.7, 0.2, M['sill'], 'interior', seg=14)
        point(f'pl{i}{j}', x, y, 3.3, 62, (1.0, 0.93, 0.72), r=0.2)
# 둥근 대리석 탁자
cyl('tableT', 0.2, 1.9, 0.73, 0.78, 0.56, M['marble'], 'props', seg=40); cyl('tableP', 0.2, 1.9, 0.05, 0.73, 0.05, M['dark'], 'props', seg=12); cyl('tableF', 0.2, 1.9, 0.0, 0.05, 0.3, M['dark'], 'props')
def chair(name, x, y, deg, m):
    """앉는 면이 +y(등받이는 -y 쪽)를 향한 의자를 만들고 돌려 놓는다."""
    o = [box(name + 's', x - 0.21, x + 0.21, y - 0.21, y + 0.21, 0.43, 0.47, m, 'props', bevel=0.01)]
    for sx in (-1, 1):
        o.append(box(name + f'lf{sx}', x + sx * 0.19 - 0.02, x + sx * 0.19 + 0.02, y + 0.17, y + 0.21, 0, 0.43, m, 'props'))
        o.append(box(name + f'lb{sx}', x + sx * 0.19 - 0.02, x + sx * 0.19 + 0.02, y - 0.21, y - 0.17, 0, 0.95, m, 'props'))
    o.append(box(name + 'b1', x - 0.21, x + 0.21, y - 0.21, y - 0.18, 0.80, 0.95, m, 'props', bevel=0.008)); o.append(box(name + 'b2', x - 0.19, x + 0.19, y - 0.205, y - 0.185, 0.60, 0.67, m, 'props'))
    rot_z(o, (x, y), deg)
chair('ch1', 0.2, 2.72, 180, M['wood'])           # 여인의 의자 (등받이가 창 쪽)
chair('ch0', 0.95, 0.95, -22, M['wood'])          # 빈 의자: 등을 보인 채 탁자를 향한다
# 찻잔과 접시
cyl('saucer', 0.34, 2.02, 0.78, 0.792, 0.085, M['cup'], 'props', seg=20); cyl('cup', 0.34, 2.02, 0.79, 0.855, 0.04, M['cup'], 'props', seg=16); cyl('plate', -0.08, 1.72, 0.78, 0.792, 0.10, M['cup'], 'props', seg=20)
# 창턱의 과일 그릇, 왼쪽의 방열기, 오른쪽 벽의 문
ball('bowl', 2.3, 4.84, 1.10, 0.24, M['bowl'], 'props', 1, 1, 0.42)
for i, (x, m, r) in enumerate([(2.2, 'fr1', 0.09), (2.38, 'fr2', 0.085), (2.3, 'fr1', 0.085)]): ball(f'fruit{i}', x, 4.84 + (x - 2.3) * 0.3, 1.22 + (0.05 if i == 2 else 0), r, M[m], 'props')
for i in range(9): box(f'rad{i}', -4.6 + i * 0.15, -4.5 + i * 0.15, 4.7, 4.9, 0.1, 0.78, M['rad'], 'props', bevel=0.01)
box('radT', -4.62, -3.28, 4.68, 4.92, 0.78, 0.82, M['rad'], 'props')
box('door', 5.16, 5.2, -0.2, 1.2, 0, 2.5, M['door'], 'interior'); box('knob', 5.12, 5.16, 0.82, 0.9, 1.0, 1.08, M['brass'], 'props')

# 여인: 초록 외투, 노란 종 모자, 털 깃
f = human('lady', (0.2, 2.66), math.radians(6), 'teacup', fm(M['coat'], SKINW, M['hairB'], FACE['lipW'], legs=M['stock']), dict(gender=0.0, age=0.4, weight=0.45), seat=0.47, cloth_push=0.028, skirt=True)
fur = [ball('lady_fur', 0, 0, 0.0, 1.0, M['fur'], 'fig', 0.115, 0.115, 0.05)]; mpfb_fig.place(fur, f['neck'] + f['neckdir'] * -0.005, f['neckdir']); mpfb_fig.attach(f, fur, 'neck01')
cloche_low('lady', f, M['hatY'])           # 원작처럼 눈썹까지 푹 눌러써 이마와 머리칼이 거의 가려지고 눈가에 그늘이 진다

world((0.012, 0.014, 0.016))
finish_scene('automat', (0.5, -0.5, 1.42), (0.25, 2.7, 1.12), 40, close=((0.7, 0.6, 1.2), (0.2, 2.6, 1.05), 34))
