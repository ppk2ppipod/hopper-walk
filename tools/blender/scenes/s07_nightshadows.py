# 밤의 그림자 (Night Shadows, 1921) — 높은 곳에서 내려다본 텅 빈 밤 모퉁이, 홀로 걷는 남자와 기둥의 긴 그림자
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(road='#2a302e', walk='#a8b0a0', fac='#1d2c27', stone='#3a423b', win='#0b100f', band='#3a4a44', awn='#4a5a52', hyd='#3a3a38', pole='#1a1c1b', brick='#3b1f1a', roof='#1b2925', suit='#1c1e22', hat='#24262a')
M = M_(C, dict(road='plaster', walk='plaster', fac='green', stone='plaster', brick='brick', awn='green'))
B('road', -70, 70, -0.3, 0, -60, 50, M['road'], 'ground'); B('walk', -30, 30, 0, 0.14, -4, 6, M['walk'], 'ground'); B('walk2', 2, 12, 0, 0.14, -40, -4, M['walk'], 'ground')
# 모퉁이 가게: 큰 진열창과 차양
B('shop', 4, 30, 0, 12, -30, -4, M['fac'], 'shell'); B('corn', 3.7, 30.3, 11.5, 12, -30.3, -3.7, M['stone'], 'shell')
B('sw1', 6, 14, 0.8, 3.2, -4.0, -3.94, M['win'], 'shell'); B('sw2', 3.94, 4.0, 0.8, 3.2, -14, -6, M['win'], 'shell'); B('band', 6, 14, 3.2, 3.5, -4.02, -3.3, M['band'], 'shell')
a = B('awn', 5.6, 14.4, 3.12, 3.2, -4.0, -2.5, M['awn'], 'shell'); a.rotation_euler = (math.radians(-22), 0, 0); a.location.z -= 0.22
wins('wa', 'x', -4.0, 5, 29, 5.4, 7, 1.2, 2, M['win'], M['stone'], 'shell'); wins('wb', 'z', 3.94, -28, -5, 5.4, 7, 1.2, 2, M['win'], M['stone'], 'shell')
CY('hyd', 2.6, 0.14, -2.8, 0.11, 0.55, M['hyd'], 'props', seg=12); BL('hydT', 2.6, 0.72, -2.8, 0.11, M['hyd'], 'props', 1, 0.7, 1)
CY('pole', 3.3, 0, -1.7, 0.1, 7, M['pole'], 'props', seg=12)
B('perch', -9, -1, 8.6, 9, 13, 17, M['roof'], 'far')            # 내려다보는 자리 (맞은편 건물 위층)
B('nb', -40, -12, 0, 10, -30, -6, M['brick'], 'far'); wins('nw', 'x', -6.0, -39, -13, 5.0, 6, 1.2, 2, M['win'], M['stone']); wins('nw2', 'z', -12.06, -29, -7, 5.0, 5, 1.2, 2, M['win'], M['stone'])

f = human('walker', (-6.0, -1.2), math.radians(90), 'stand', fm(M['suit']), dict(age=0.5), floor=0.14, cloth_push=0.02, collar=True); fedora('walker', f, M['hat']); collar('walker', f)
f['obj'].visible_shadow = False            # 걷는 사람의 그림자는 굽지 않는다 (앱에서 따라다니는 그림자를 그린다)

point('lamp', 17.0, -2.4, 5.5, 5200, (0.94, 0.96, 0.84), r=0.12)            # 화면 밖 오른쪽의 가로등: 그림자가 길게 눕는다
point('lamp2', -22.0, -3.0, 6.5, 1400, (0.80, 0.88, 0.86), r=0.2)
world((0.020, 0.030, 0.036))
finish_scene('nightshadows', (-5, -14, 9 + 1.6), (-2.5, -0.6, 0), 52)
