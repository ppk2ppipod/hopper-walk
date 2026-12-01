# 맨해튼 브리지 루프 (Manhattan Bridge Loop, 1928) — 길게 가로지르는 옹벽과 고가 선로, 홀로 걷는 남자
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(10)

C = dict(road='#7a7c74', walk='#a9a999', wall='#a8a698', cap='#8e8c7e', pil='#96948a', iron='#1f4434', cream='#e4dfc4', win='#1a2226', shade='#8a9a6a', trim='#b8ae98',
         c0='#8c3b2a', c1='#9a6a3c', c2='#6e2c22', c3='#a8825a', c4='#7a4a3a', c5='#8a8474', c6='#93402e', tank='#5a4030', tankR='#4a3428', tower='#5a3a30', far='#38424a',
         bill='#d8c890', billF='#3a4a44', hyd='#7a2a22', suit='#2a2c30', hat='#2e3034')
M = M_(C, dict(road='plaster', walk='plaster', wall='plaster', cap='plaster', c0='brick', c2='brick', c6='brick', c1='plaster', c3='plaster', c4='brick', c5='plaster'))
B('road', -160, 160, -0.3, 0, -80, 60, M['road'], 'ground'); B('walk', -120, 120, 0, 0.14, -4, 4.4, M['walk'], 'ground')
# 돌 옹벽과 그 위의 고가 선로
B('wall', -120, 120, 0, 3.6, -7, -4, M['wall'], 'shell'); B('cap', -120, 120, 3.6, 3.9, -7.2, -3.8, M['cap'], 'shell')
x = -118; i = 0
while x < 120: B(f'pil{i}', x, x + 0.4, 0, 3.6, -4, -3.9, M['pil'], 'shell'); x += 6; i += 1
x = -60.0; i = 0
while x < 60: B(f'rp{i}', x, x + 0.08, 3.9, 5.0, -4.1, -4.02, M['iron'], 'props'); x += 1.6; i += 1
B('rail', -120, 120, 5.0, 5.1, -4.12, -4.0, M['iron'], 'props')
B('tall', 3, 3.16, 3.9, 10.4, -5.2, -5.04, M['iron'], 'props'); B('tallA', 3, 4.6, 10.2, 10.36, -5.2, -5.04, M['iron'], 'props'); BL('tallG', 4.6, 10.0, -5.12, 0.26, M['cream'], 'props')
for i, x in enumerate((-30, 34)): B(f'tp{i}', x, x + 0.14, 3.9, 9, -6, -5.86, M['iron'], 'props')
# 뒤쪽의 낡은 공동주택들, 물탱크, 굴뚝
x = -110.0; i = 0
while x < 110:
    w = 12 + R.random() * 12; h = 11 + R.random() * 12
    block(f'bk{i}', x, x + w, -24, -12, h, M[f'c{i % 7}'], 'z+', M['win'], M['trim'], y0=5.2, bay=2.4, shade=lambda a, f, i=i: (M['shade'], 0.5) if (a + f + i) % 3 == 0 else None)
    if i % 3 == 1: CY(f'tk{i}', x + w * 0.5, h + 1.4, -18, 1.4, 2.6, M['tank'], 'far', seg=14); cyl(f'tkr{i}', x + w * 0.5, 18, h + 4.0, h + 5.0, 1.5, M['tankR'], 'far', seg=14, r2=0.1); CY(f'tkl{i}', x + w * 0.5, h, -18, 0.9, 1.4, M['tankR'], 'far', seg=8)
    x += w + 0.2; i += 1
B('tower', -52, -49.4, 0, 30, -30, -27.4, M['tower'], 'far'); B('farb', 60, 68, 0, 40, -60, -52, M['far'], 'far')
B('bill', -24, -12, 5.6, 9.2, -11.9, -11.8, M['bill'], 'far'); B('billF', -24.2, -11.8, 5.4, 5.6, -11.95, -11.75, M['billF'], 'far')
# 가로등과 소화전
B('lp', -16.07, -15.93, 0, 4.8, 3.13, 3.27, M['iron'], 'props'); BL('lpG', -16, 5.02, 3.2, 0.24, M['cream'], 'props'); CY('hyd', 12, 0.14, 3.4, 0.11, 0.55, M['hyd'], 'props', seg=12)

f = human('walker', (-13.0, -2.2), math.radians(90), 'stand', fm(M['suit']), dict(age=0.5), floor=0.14, cloth_push=0.02, collar=True); fedora('walker', f, M['hat']); collar('walker', f)
f['obj'].visible_shadow = False

sun('sun', (-0.8, 0.54, -0.26), 3.4, (1.0, 0.93, 0.80), angle=1.5)
world((0.52, 0.60, 0.68), 0.9)
finish_scene('bridgeloop', (-5, -17, 1.7), (-3, 5, 5), 52)
