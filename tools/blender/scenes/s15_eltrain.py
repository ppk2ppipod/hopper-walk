# 고가 열차의 밤 (Night on the El Train, 1918) — 불 켜진 밤 열차 칸, 벽을 따라 놓인 긴 의자에 바짝 붙어 앉아 이야기하는 남녀.
# 남자는 여인 쪽으로 몸을 기울이고, 모자를 쓴 여인은 고개를 숙여 듣는다. 창밖은 깜깜하다.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(floor='#5a3a22', ceil='#e6dfb4', wl='#b9b07c', wd='#7a6a3a', pane='#0b1014', top='#4a6a52', seat='#c9a650', back='#b8943f', pole='#8a8a80', strap='#3a2c20', door='#3a2c20',
         suit='#26282e', hat='#2c2e32', dress='#3a3a46', hatW='#4a3a40', hairW='#2a1e18', blouse='#ece8dc', skirt='#2a2a30', straw='#d8c890')
M = M_(C, dict(floor='wood', wl='plaster', ceil='plaster', seat='wood', back='wood', wd='wood', door='wood'))
GLOW = mat('glow', '#fff0c0', vary=0.0, emit=5.0)
B('ground', -40, 40, -0.4, -0.1, -40, 40, M['pane'], 'far')
B('floor', -1.5, 1.5, -0.1, 0, -10, 4, M['floor'], 'interior'); B('ceil', -1.5, 1.5, 2.5, 2.6, -10, 4, M['ceil'], 'interior')
for s in (-1, 1):
    a, b = sorted((s * 1.5, s * 1.6))
    B(f'wlo{s}', a, b, 0, 1.15, -10, 4, M['wl'], 'interior'); B(f'whi{s}', a, b, 2.1, 2.5, -10, 4, M['wl'], 'interior')
    z = -10.0; i = 0
    while z < 4:
        B(f'post{s}_{i}', a, b, 1.15, 2.1, z, z + 0.22, M['wl'], 'interior'); B(f'pane{s}_{i}', a + 0.04, b - 0.0, 1.15, 2.1, z + 0.22, min(4, z + 1.4), M['pane'], 'interior')
        B(f'top{s}_{i}', (a if s < 0 else a - 0.04), (b + 0.04 if s < 0 else b), 1.75, 2.1, z + 0.22, min(4, z + 1.4), M['top'], 'interior'); z += 1.4; i += 1
    # 벽을 따라 길게 놓인 등나무 의자
    a, b = sorted((s * 0.92, s * 1.5)); B(f'seat{s}', a, b, 0.38, 0.47, -9.6, 3.2, M['seat'], 'props')
    a2, b2 = sorted((s * 1.36, s * 1.5)); B(f'back{s}', a2, b2, 0.47, 1.1, -9.6, 3.2, M['back'], 'props')
    a3, b3 = sorted((s * 0.95, s * 1.5)); B(f'base{s}', a3, b3, 0, 0.38, -9.6, 3.2, M['wd'], 'props')
B('endB', -1.5, 1.5, 0, 2.5, -10.1, -10, M['wl'], 'interior'); B('doorB', -0.4, 0.4, 0, 2.05, -10, -9.95, M['door'], 'interior'); B('doorW', -0.28, 0.28, 1.1, 1.9, -9.95, -9.93, M['pane'], 'interior')
B('endF', -1.5, 1.5, 0, 2.5, 4, 4.1, M['wl'], 'interior')
# 둥근 천장(양쪽으로 기운 면)과 매달린 손잡이 끈
for s_ in (-1, 1): Q(f'arch{s_}', [(s_ * 1.5, 2.5, -10), (s_ * 1.5, 2.5, 4), (s_ * 0.7, 2.85, 4), (s_ * 0.7, 2.85, -10)], M['ceil'], 'interior', 0.03)
B('ceilTop', -0.7, 0.7, 2.85, 2.9, -10, 4, M['ceil'], 'interior')
z = -9.0
while z < 3.5:
    for xs in (-0.55, 0.55): B(f'strap{xs}{z:.1f}', xs - 0.012, xs + 0.012, 2.25, 2.68, z - 0.012, z + 0.012, M['strap'], 'props'); cyl(f'ring{xs}{z:.1f}', xs, -z, 2.2, 2.25, 0.045, M['strap'], 'props', seg=12)
    z += 1.0
z = -8.5
while z < 3.5:
    BL(f'lamp{z:.1f}', 0, 2.44, z, 0.1, GLOW, 'interior'); point(f'pl{z:.1f}', 0, -z, 2.3, 30, (1.0, 0.92, 0.7), r=0.12); z += 2.4

# 왼쪽 의자의 두 사람: 남자는 여인 쪽으로 몸을 돌려 말을 걸고, 여인은 고개를 숙여 듣는다
man = human('man', (-1.14, 4.75), math.radians(90 + 30), 'lap', fm(M['suit']), dict(age=0.4), seat=0.47, cloth_push=0.02, collar=True, look=22); collar('man', man)
hp = [cyl('boat_c', 0, 0, 0, 0.08, 0.1, M['straw'], 'fig', seg=20), cyl('boat_b', 0, 0, -0.01, 0.0, 0.17, M['straw'], 'fig', seg=20)]
c = man['neck'] + man['front'] * 0.42; mpfb_fig.place(hp, Vector((c.x, c.y, 0.62)), Vector((0, 0, 1))); mpfb_fig.attach(man, hp, 'spine01')     # 무릎 위의 밀짚모자
w = human('woman', (-1.14, 5.6), math.radians(90 - 14), 'lap', fm(M['blouse'], SKINW, M['hairW'], FACE['lipW'], legs=M['skirt']), dict(gender=0.0, age=0.3, weight=0.45), seat=0.47, cloth_push=0.016, look=-16, hair_push=0.02); long_hair('woman', w, M['hairW'])

world((0.01, 0.012, 0.015))
finish_scene('eltrain', (0.9, 1.0, 1.55), (-1.1, 5.3, 1.05), 50, close=((0.4, 3.6, 1.3), (-1.1, 5.3, 1.1), 40))
