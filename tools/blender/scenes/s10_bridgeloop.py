# 맨해튼 브리지 루프 (Manhattan Bridge Loop, 1928) — 길게 가로지르는 옹벽과 고가 선로, 홀로 걷는 남자
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(10)

C = dict(road='#b8b4a2', walk='#cfcab4', wall='#4a4438', cap='#6a6250', pil='#96948a', iron='#221c18', cream='#e4dfc4', win='#1a2226', shade='#8a9a6a', trim='#b8ae98',
         c0='#8c3b2a', c1='#9a6a3c', c2='#6e2c22', c3='#a8825a', c4='#7a4a3a', c5='#8a8474', c6='#93402e', tank='#5a4030', tankR='#4a3428', tower='#5a3a30', far='#38424a',
         bill='#d8c890', billF='#3a4a44', hyd='#7a2a22', suit='#2a2c30', hat='#2e3034')
M = M_(C, dict(road='plaster', walk='plaster', wall='plaster', cap='plaster', c0='brick', c2='brick', c6='brick', c1='plaster', c3='plaster', c4='brick', c5='plaster'))
B('road', -160, 160, -0.3, 0, -80, 60, M['road'], 'ground'); B('walk', -120, 120, 0, 0.14, -4, 4.4, M['walk'], 'ground')
# 돌 옹벽과 그 위의 고가 선로
B('wall', -120, 120, 0, 3.6, -7, -4, M['wall'], 'shell'); B('cap', -120, 120, 3.6, 3.9, -7.2, -3.8, M['cap'], 'shell')
# 옹벽 위의 검은 강철 문틀(고가 선로의 기둥): 왼쪽에 큰 것 하나, 작은 것 둘, 오른쪽에 외팔 기둥
def portal(name, x0, x1, top, z=-5.6, w=0.5):
    for i, x in enumerate((x0, x1)):
        B(f'{name}L{i}', x - w / 2, x + w / 2, 3.9, top, z - 0.3, z + 0.3, M['iron'], 'props'); B(f'{name}P{i}', x - 0.6, x + 0.6, 3.9, 4.4, z - 0.6, z + 0.6, M['cream'], 'props')
        for k in range(int((top - 4.4) / 0.6)): B(f'{name}X{i}{k}', x - w / 2 - 0.02, x + w / 2 + 0.02, 4.6 + k * 0.6, 4.66 + k * 0.6, z + 0.3, z + 0.32, M['far'], 'props')
    B(f'{name}T', x0 - w / 2, x1 + w / 2, top - 0.5, top, z - 0.3, z + 0.3, M['iron'], 'props')
portal('pA', -8.6, -4.2, 10.4); portal('pB', -17.5, -15.0, 8.2, z=-8.0, w=0.35); portal('pC', -1.2, 1.2, 7.6, z=-9.5, w=0.35)
B('arm1', 10.5, 10.85, 3.9, 9.6, -6.5, -6.15, M['iron'], 'props'); B('arm1T', 10.5, 12.6, 9.3, 9.6, -6.5, -6.15, M['iron'], 'props')
# 뒤쪽의 낡은 공동주택들, 물탱크, 굴뚝
x = -110.0; i = 0
while x < 110:
    w = 12 + R.random() * 12; h = 7 + R.random() * 6
    block(f'bk{i}', x, x + w, -30, -18, h, M[f'c{i % 7}'], 'z+', M['win'], M['trim'], y0=5.2, bay=2.4, shade=lambda a, f, i=i: (M['shade'], 0.5) if (a + f + i) % 3 == 0 else None)
    if i % 3 == 1: CY(f'tk{i}', x + w * 0.5, h + 1.4, -18, 1.4, 2.6, M['tank'], 'far', seg=14); cyl(f'tkr{i}', x + w * 0.5, 18, h + 4.0, h + 5.0, 1.5, M['tankR'], 'far', seg=14, r2=0.1); CY(f'tkl{i}', x + w * 0.5, h, -18, 0.9, 1.4, M['tankR'], 'far', seg=8)
    x += w + 0.2; i += 1
B('tower', -52, -49.4, 0, 30, -30, -27.4, M['tower'], 'far'); block('tan', -1, 6, -26, -19, 17, M['c3'], 'z+', M['win'], M['trim'], 'far', y0=4.2, bay=1.6)
for k in range(5): B(f'fe{k}', 1.0, 3.6, 5.6 + k * 2.8, 5.7 + k * 2.8, -18.9, -18.3, M['iron'], 'far'); B('farb', 60, 68, 0, 40, -60, -52, M['far'], 'far')

# 오른쪽 앞의 장식 가로등 (둥근 유리 등)
CY('lpB', 8.6, 0.14, 4.2, 0.18, 0.6, M['iron'], 'props', seg=12); CY('lp', 8.6, 0.74, 4.2, 0.07, 5.2, M['iron'], 'props', seg=10)
CY('lpC', 8.6, 5.9, 4.2, 0.2, 0.15, M['iron'], 'props', seg=12); BL('lpG', 8.6, 6.35, 4.2, 0.28, M['cream'], 'props', 1, 1.3, 1); CY('lpT', 8.6, 6.7, 4.2, 0.18, 0.25, M['iron'], 'props', seg=12, r2=0.03)

f = human('walker', (-14.0, -2.6), math.radians(-90), 'stand', fm(M['suit']), dict(age=0.5), floor=0.14, cloth_push=0.02, collar=True); fedora('walker', f, M['hat']); collar('walker', f)
f['obj'].visible_shadow = False

sun('sun', (-0.35, -0.55, -0.76), 3.4, (1.0, 0.93, 0.80), angle=1.5)
world((0.52, 0.60, 0.68), 0.9)
finish_scene('bridgeloop', (-2, -20, 1.6), (-2, 6, 4.6), 46)
