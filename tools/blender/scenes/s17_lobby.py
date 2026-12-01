# 호텔 로비 (Hotel Lobby, 1943) — 저녁의 호텔 로비. 짙은 정장의 노신사가 서 있고, 붉은 원피스에 모자를 쓴 아내가 그 곁 안락의자에 앉아 있다.
# 오른쪽에는 파란 원피스의 젊은 금발 여인이 다리를 꼬고 앉아 책을 읽는다. 뒤편 접수대에는 직원. 크림색 기둥, 초록 양탄자, 벽의 풍경화.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(floor='#8a6a40', ceil='#ece6c4', back='#e4dbb2', left='#d8cfa6', right='#dcd3aa', front='#c9c098', rug='#2f6a4c', gold='#c9a04c', panel='#4a2c1c', desk='#5a3420', deskT='#6a4028',
         lampP='#3a2c20', lampG='#3f7a54', keys='#3a2418', box='#6a4a2c', door='#3a2418', doorD='#1a1a1c', col='#efe8c8', colB='#e0d8b4', frame='#b8943a', pic='#4a6a5a', picG='#8a9a6a',
         chB='#3a5a7a', chR='#7a3a2a', suit='#2a2c34', red='#a8322a', hatB='#2a3a5a', hairG='#c8c4b8', blue='#3a5a9a', blond='#e0c070', clerk='#2a2a2e', book='#e8e2cc')
M = M_(C, dict(floor='wood', ceil='plaster', back='plaster', left='plaster', right='plaster', front='plaster', panel='wood', desk='wood', deskT='wood', keys='wood', door='wood', col='plaster', rug='green'))
B('ground', -30, 30, -0.4, -0.2, -30, 30, M['floor'], 'far')
B('floor', -6, 6, -0.2, 0.0, -8, 4.4, M['floor'], 'interior'); B('ceil', -6, 6, 4.2, 4.4, -8, 4.4, M['ceil'], 'interior')
B('wB', -6.2, 6.2, 0, 4.2, -8.2, -8, M['back'], 'interior'); B('wL', -6.2, -6, 0, 4.2, -8, 4.4, M['left'], 'interior'); B('wR', 6, 6.2, 0, 4.2, -8, 4.4, M['right'], 'interior'); B('wF', -6.2, 6.2, 0, 4.2, 4.4, 4.6, M['front'], 'interior')
B('rug', -1.6, 3.4, 0, 0.02, -8, 4.4, M['rug'], 'interior'); B('rugL', -1.7, -1.6, 0, 0.025, -8, 4.4, M['gold'], 'interior'); B('rugR', 3.4, 3.5, 0, 0.025, -8, 4.4, M['gold'], 'interior')
# 짙은 나무 벽판과 접수대, 초록 갓의 등, 열쇠함
B('panel', -6, 6, 0, 1.3, -7.98, -7.9, M['panel'], 'interior')
B('desk', 1.6, 5.6, 0, 1.2, -7.2, -6.2, M['desk'], 'props'); B('deskT', 1.5, 5.7, 1.2, 1.27, -7.3, -6.1, M['deskT'], 'props')
CY('lampP', 4.6, 1.27, -6.7, 0.03, 0.4, M['lampP'], 'props', seg=8); BL('lampG', 4.6, 1.72, -6.7, 0.2, M['lampG'], 'props', 1, 0.6, 1)
B('keys', 2.0, 5.2, 1.3, 3.2, -7.9, -7.86, M['keys'], 'interior')
for i in range(4):
    for j in range(3): B(f'kb{i}{j}', 2.1 + i * 0.78, 2.78 + i * 0.78, 1.4 + j * 0.6, 1.9 + j * 0.6, -7.86, -7.84, M['box'], 'interior')
B('door', -4.6, -3.2, 0, 2.7, -7.9, -7.84, M['door'], 'interior'); B('doorD', -4.4, -3.4, 0.1, 2.5, -7.84, -7.82, M['doorD'], 'interior')
# 세로 홈이 진 크림색 기둥
for i, (x, z) in enumerate([(-1.9, -4.4), (3.7, -4.4)]):
    CY(f'col{i}', x, 0.3, z, 0.3, 3.6, M['col'], 'props', seg=20)
    for k in range(10):
        a = k / 10 * 2 * math.pi; CY(f'fl{i}{k}', x + math.cos(a) * 0.3, 0.35, z + math.sin(a) * 0.3, 0.025, 3.5, M['colB'], 'props', seg=6)
    B(f'cb{i}', x - 0.4, x + 0.4, 0, 0.3, z - 0.4, z + 0.4, M['colB'], 'props'); B(f'ct{i}', x - 0.42, x + 0.42, 3.9, 4.2, z - 0.42, z + 0.42, M['colB'], 'props')
# 왼쪽 벽의 풍경화
B('frame', -5.98, -5.92, 1.5, 2.8, -3.6, -1.6, M['frame'], 'interior'); B('pic', -5.92, -5.9, 1.62, 2.68, -3.48, -1.72, M['pic'], 'interior'); B('picG', -5.9, -5.89, 1.62, 2.0, -3.48, -1.72, M['picG'], 'interior')
# 안락의자 (deg=0 이면 앉은 사람이 +z를 본다)
def armchair(name, x, z, deg, m):
    o = [box(name + 's', x - 0.42, x + 0.42, -z - 0.42, -z + 0.42, 0.12, 0.44, m, 'props', bevel=0.04), box(name + 'b', x - 0.42, x + 0.42, -z + 0.30, -z + 0.46, 0.44, 1.0, m, 'props', bevel=0.04)]
    for s in (-1, 1): o.append(box(name + f'a{s}', x + s * 0.42 - 0.08, x + s * 0.42 + 0.08, -z - 0.42, -z + 0.42, 0.12, 0.66, m, 'props', bevel=0.03))
    rot_z(o, (x, -z), deg)
armchair('chA', -2.9, -2.6, math.degrees(1.1), M['chB']); armchair('chB', 2.5, -1.9, math.degrees(-1.2), M['chR']); armchair('chC', -4.6, 0.6, 90, M['chB'])

# 노신사: 짙은 정장, 아내 곁에 서서 다른 곳을 본다
man = human('man', (-3.7, 3.3), math.radians(57), 'stand', fm(M['suit'], SKIN, M['hairG']), dict(age=0.85, weight=0.55), floor=0.02, cloth_push=0.02, collar=True); collar('man', man)
# 아내: 붉은 원피스에 짙은 파랑 모자, 안락의자에 앉아 손을 무릎에
wife = human('wife', (-2.9, 2.6), 1.1, 'lap', fm(M['red'], SKINW, M['hairG'], FACE['lipW'], legs=SKINW), dict(gender=0.0, age=0.8, weight=0.6), seat=0.46, skirt=True, cloth_push=0.016); cloche('wife', wife, M['hatB'])
# 젊은 금발 여인: 파란 원피스, 책을 무릎에 놓고 읽는다
girl = human('girl', (2.5, 1.9), -1.2, 'read', fm(M['blue'], SKINW, M['blond'], FACE['lipW'], legs=SKINW), dict(gender=0.0, age=0.3, weight=0.45), seat=0.46, skirt=True, sleeves='short', cloth_push=0.014, hair_push=0.02)
long_hair('girl', girl, M['blond'], parts=((-0.12, 0.03, 0.09),))
bk = [box('book', -0.12, 0.12, -0.08, 0.08, -0.01, 0.01, M['book'], 'fig')]; c = girl['neck'] + girl['front'] * 0.34; bk[0].location = (c.x, c.y, 0.86); bk[0].rotation_euler = (math.radians(-30), 0, -1.2); mpfb_fig.attach(girl, bk, 'spine03')
# 접수대의 직원
clerk = human('clerk', (3.4, 7.6), 0.0, 'stand', fm(M['clerk']), dict(age=0.4), floor=0.0, cloth_push=0.02, collar=True); collar('clerk', clerk)

for i, (x, z) in enumerate([(-2.5, -1.0), (2.5, -1.0), (0, -5.5)]): area(f'L{i}', x, -z, 4.1, 2.4, 2.4, 260, (1.0, 0.94, 0.78))
world((0.02, 0.02, 0.02))
finish_scene('lobby', (0.6, -3.8, 1.3), (0, 3.0, 1.0), 56, close=((-0.4, -0.2, 1.2), (-2.9, 2.6, 1.0), 42))
