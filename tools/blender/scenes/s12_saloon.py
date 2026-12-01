# 코너 살롱 (Corner Saloon, 1913) — 붉은 벽돌 건물 모퉁이의 초록 술집, 그 앞에 모여 선 사람들과 뒤편의 공장 굴뚝
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(road='#8c8c84', walk='#b0ae9e', brick='#8c3b2a', brickD='#6e2c22', green='#1f4434', pane='#2a3a34', gold='#c9a04c', door='#3a2418', trim='#c9c0a0', shade='#8a9a6a', shadeW='#e8e4d4', win='#1a2226',
         pole='#3a2c20', hyd='#7a2a22', cream='#e4dfc4', b0='#7a4a3a', b1='#8a8474', b2='#6a6a64', stack='#5a3a30', s1='#1e2024', s2='#2a2420', s3='#22262c', dress='#3a2a30', hat='#26282c', hatW='#2a2026')
M = M_(C, dict(road='plaster', walk='plaster', brick='brick', b0='brick', b1='plaster', b2='plaster', green='green', stack='brick'))
B('road', -160, 160, -0.3, 0, -120, 70, M['road'], 'ground'); B('walk', -40, 10.5, 0, 0.14, -16, 3.2, M['walk'], 'ground'); B('walk2', 7.5, 10.5, 0, 0.14, -60, -16, M['walk'], 'ground')
# 모퉁이의 붉은 벽돌 건물, 아래층은 짙은 초록의 술집
block('main', -9, 7.5, -15, -2, 13.4, M['brick'], 'z+ x+', M['win'], M['trim'], 'shell', y0=5.2, fh=3.6, bay=2.8, wh=2.1, cornice=M['brickD'], shade=lambda i, f: (M['shade'], 0.4) if (i + f) % 2 else (M['shadeW'], 0.3))
B('gz', -9.06, 7.56, 0.14, 4.2, -2.06, -1.94, M['green'], 'shell'); B('gx', 7.44, 7.56, 0.14, 4.2, -15, -2, M['green'], 'shell')
for i, (a, b) in enumerate([(-8.2, -4.4), (-3.6, 0.2), (2.4, 6.2)]): B(f'sw{i}', a, b, 1.0, 3.3, -1.94, -1.9, M['pane'], 'shell'); B(f'swb{i}', a, b, 2.5, 2.56, -1.9, -1.88, M['gold'], 'shell')
B('door', 0.7, 1.9, 0.14, 3.0, -1.94, -1.9, M['door'], 'shell'); B('signband', -8.6, 7, 3.5, 4.0, -1.94, -1.9, M['gold'], 'shell')
text3d('signT', 'CORNER  SALOON', (-6.4, 1.885, 3.62), 11.0, 0.3, M['green'], 'shell')
for i, (a, b) in enumerate([(-13.5, -10.2), (-8.6, -5), (-3.8, -2.6)]): B(f'swx{i}', 7.56, 7.6, 1.0, 3.3, a, b, M['pane'], 'shell')
B('lp', -11.57, -11.43, 0, 5, 1.53, 1.67, M['green'], 'props'); BL('lpG', -11.5, 5.22, 1.6, 0.24, M['cream'], 'props'); CY('hyd', 9, 0.14, 0.6, 0.11, 0.55, M['hyd'], 'props', seg=12)
CY('tpole', 9.4, 0, -3.2, 0.12, 9, M['pole'], 'props', seg=10); B('tarm', 8.2, 10.6, 8.2, 8.34, -3.26, -3.14, M['pole'], 'props')
# 뒤편의 건물들과 공장 굴뚝
block('nbL', -38, -11, -16, -3, 10, M['b0'], 'z+', M['win'], M['trim']); block('nbR', 16, 44, -30, -6, 9, M['b1'], 'x- z+', M['win'], M['trim']); block('nbF', 12, 40, -70, -40, 16, M['b2'], 'x- z+', M['win'], M['trim'])
for i, (x, z, h) in enumerate([(24, -52, 34), (34, -58, 28), (-26, -40, 30)]): B(f'stack{i}', x - 1.2, x + 1.2, 0, h, z - 1.2, z + 1.2, M['stack'], 'far')

# 모퉁이에 모여 선 사람들과 지나는 사람
def man(name, x, z, deg, cloth, pose='stand'):
    f = human(name, (x, -z), math.radians(deg), pose, fm(cloth), dict(age=0.55), floor=0.14, cloth_push=0.02, collar=True); fedora(name, f, M['hat']); collar(name, f); return f
man('m1', -3.0, 0.2, 17, M['s1'], 'arms'); man('m2', -1.9, 0.5, -46, M['s2']); man('m3', 0.2, 0.9, 149, M['s3'], 'think')
w = human('w1', (3.6, -0.3), math.radians(-137), 'stand', fm(M['dress'], SKINW, HAIRD, FACE['lipW']), dict(gender=0.0, age=0.5), floor=0.14, skirt=True, cloth_push=0.016); cloche('w1', w, M['hatW'])
p = man('walker', -15.0, 1.8, 90, M['s1']); p['obj'].visible_shadow = False

sun('sun', (-0.55, 0.62, -0.55), 3.4, (1.0, 0.94, 0.82), angle=1.5)
world((0.54, 0.62, 0.70), 0.9)
finish_scene('saloon', (5, -11, 1.7), (-1, 3, 2.8), 52, close=((-0.5, -4.5, 1.6), (-1.6, -0.5, 1.4), 40))
