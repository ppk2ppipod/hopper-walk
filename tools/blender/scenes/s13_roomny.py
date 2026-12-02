# 뉴욕의 방 (Room in New York, 1932) — 밤, 바깥에서 창 너머로 바짝 들여다본 노란 벽의 방. 방이 화면을 가득 채운다.
# 가운데 왼쪽: 분홍빛 붉은 안락의자에 흰 셔츠·검은 조끼의 남자가 몸을 숙이고 신문을 펼쳐 읽는다.
# 가운데: 짙은 나무 둥근 탁자(가운데 흰 덧깔개). 그 뒤로 커다란 주황 갈색 나무 문.
# 오른쪽: 붉은 민소매 원피스의 여인이 검은 피아노 앞에 옆으로 앉아 고개를 숙이고 건반 하나를 누른다. 피아노 위에 붉은 갓의 등.
# 노란 벽에 액자 셋. 왼쪽에는 어두운 건물 벽과 덧문, 아래로는 어두운 창턱이 가로지른다.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(road='#1c2423', fac='#24282a', stone='#3a3c38', shutter='#4a4c48', wall='#d8b850', wallS='#c8a844', floor='#5a3a24', ceil='#e4d48a', door='#b8743a', doorP='#9a5c2c',
         frame='#6a4a2a', pic1='#8a7a6a', pic2='#5a5a5a', arm='#c8504a', armD='#a83e3a', table='#5a3a22', doily='#ece8dc', piano='#141414', keys='#f0ece0', lampR='#c8302a',
         shirt='#ecebe4', vest='#1e1e22', red='#d0402a', hairM='#7a4a2a', hairK='#241a14', paper='#e6e1cc')
M = M_(C, dict(fac='plaster', stone='plaster', wall='plaster', wallS='plaster', ceil='plaster', floor='wood', door='wood', doorP='wood', table='wood', arm='plaster', armD='plaster'))
LAMPS = mat('lampShade', '#d8402a', vary=0.03, emit=1.4)
F0, Y1, X0, X1, BZ = 1.1, 4.3, -2.8, 2.8, -3.0
B('road', -60, 60, -0.3, 0, -20, 40, M['road'], 'ground')
# 어두운 건물 벽과 창 (방이 화면을 채울 만큼 넓게 열린 창)
B('fLow', -20, 20, 0, F0, -8, 0, M['fac'], 'shell'); B('fUp', -20, 20, Y1, 14, -8, 0, M['fac'], 'shell'); B('fL', -20, X0, F0, Y1, -8, 0, M['fac'], 'shell'); B('fR', X1, 20, F0, Y1, -8, 0, M['fac'], 'shell')
B('sill', X0 - 0.4, X1 + 0.4, F0 - 0.3, F0, -0.1, 0.45, M['stone'], 'shell')
B('jambL', X0 - 0.5, X0, F0, Y1, -0.05, 0.4, M['stone'], 'shell'); B('shut', X0 - 1.6, X0 - 0.5, F0, Y1, 0.0, 0.1, M['shutter'], 'shell')
for k in range(4): B(f'shp{k}', X0 - 1.5, X0 - 0.6, F0 + 0.2 + k * 0.78, F0 + 0.85 + k * 0.78, 0.1, 0.12, M['fac'], 'shell')
# 방: 노란 벽, 짙은 나무 바닥
B('back', X0, X1, F0, Y1, BZ - 0.15, BZ, M['wall'], 'interior'); B('sL', X0 + 0.02, X0 + 0.08, F0, Y1, BZ, -0.02, M['wallS'], 'interior'); B('sR', X1 - 0.08, X1 - 0.02, F0, Y1, BZ, -0.02, M['wallS'], 'interior')
B('rfloor', X0, X1, F0 + 0.01, F0 + 0.04, BZ, -0.02, M['floor'], 'interior'); B('rceil', X0, X1, Y1 - 0.08, Y1 - 0.03, BZ, -0.02, M['ceil'], 'interior')
# 커다란 주황 갈색 나무 문
B('door', 0.35, 1.65, F0, F0 + 2.9, BZ, BZ + 0.06, M['door'], 'interior')
for k in range(5): B(f'dp{k}', 0.5, 1.5, F0 + 0.2 + k * 0.54, F0 + 0.62 + k * 0.54, BZ + 0.06, BZ + 0.08, M['doorP'], 'interior')
B('doorF', 0.25, 1.75, F0, F0 + 3.0, BZ, BZ + 0.03, M['frame'], 'interior')
# 액자 셋
B('p1', -1.6, -0.5, F0 + 1.7, F0 + 2.45, BZ, BZ + 0.05, M['frame'], 'props'); B('p1i', -1.5, -0.6, F0 + 1.8, F0 + 2.35, BZ + 0.05, BZ + 0.06, M['pic1'], 'props')
B('p2', X0 + 0.08, X0 + 0.12, F0 + 1.6, F0 + 2.5, -2.4, -1.8, M['frame'], 'props'); B('p3', 2.0, 2.6, F0 + 1.8, F0 + 2.6, BZ, BZ + 0.05, M['frame'], 'props'); B('p3i', 2.08, 2.52, F0 + 1.88, F0 + 2.52, BZ + 0.05, BZ + 0.06, M['pic2'], 'props')
# 분홍빛 붉은 안락의자 (둥글게 부푼 등받이와 팔걸이)
AX, AZ = -1.3, -1.6
B('armS', AX - 0.45, AX + 0.4, F0, F0 + 0.45, AZ - 0.45, AZ + 0.45, M['armD'], 'props', bevel=0.08)
B('armB', AX - 0.62, AX - 0.32, F0 + 0.3, F0 + 1.15, AZ - 0.55, AZ + 0.55, M['arm'], 'props', bevel=0.14)
for s_ in (-1, 1): B(f'armA{s_}', AX - 0.5, AX + 0.4, F0 + 0.3, F0 + 0.72, AZ + s_ * 0.5 - 0.12, AZ + s_ * 0.5 + 0.12, M['arm'], 'props', bevel=0.1)
# 짙은 나무 둥근 탁자와 흰 덧깔개
CY('tableT', 0.35, F0 + 0.72, -1.6, 0.62, 0.05, M['table'], 'props', seg=40); CY('doily', 0.35, F0 + 0.77, -1.6, 0.26, 0.005, M['doily'], 'props', seg=24)
CY('tableL', 0.35, F0, -1.6, 0.07, 0.72, M['table'], 'props', seg=10); CY('tableF', 0.35, F0, -1.6, 0.3, 0.05, M['table'], 'props', seg=16)
# 검은 피아노와 붉은 갓의 등
B('piano', 2.0, 2.75, F0, F0 + 1.45, -2.7, -0.9, M['piano'], 'props'); B('keys', 1.82, 2.0, F0 + 0.72, F0 + 0.78, -2.55, -1.05, M['keys'], 'props'); B('keyB', 1.8, 2.0, F0 + 0.6, F0 + 0.72, -2.65, -0.95, M['piano'], 'props')
CY('lampB', 2.35, F0 + 1.45, -2.4, 0.03, 0.35, M['piano'], 'props', seg=8); CY('lampS', 2.35, F0 + 1.8, -2.4, 0.2, 0.3, LAMPS, 'props', seg=16, r2=0.15)
CY('stool', 1.45, F0, -1.8, 0.2, 0.47, M['piano'], 'props', seg=16)

# 남자: 흰 셔츠·검은 조끼, 안락의자에서 몸을 숙여 신문을 읽는다
man = human('man', (AX - 0.05, -AZ), math.radians(80), 'read', fm(M['shirt'], SKIN, M['hairM'], legs=M['vest']), dict(age=0.45, weight=0.55), seat=F0 + 0.45, cloth_push=0.018, collar=True); collar('man', man)
vest = [ball('man_vest', 0, 0, 0, 1.0, M['vest'], 'fig', 0.17, 0.12, 0.22)]; c = man['neck'] - man['neckdir'] * 0.24 + man['front'] * 0.075; vest[0].location = c; mpfb_fig.attach(man, vest, 'spine03')
pp = [box('paper', -0.26, 0.26, -0.004, 0.004, -0.2, 0.2, M['paper'], 'fig')]; c = man['neck'] + man['front'] * 0.42; pp[0].location = (c.x, c.y, F0 + 1.02); pp[0].rotation_euler = (math.radians(35), 0, math.radians(80)); mpfb_fig.attach(man, pp, 'spine03')
# 여인: 붉은 민소매 원피스, 피아노를 향해 옆으로 앉아 고개를 숙이고 건반을 누른다
w = human('woman', (1.42, 1.8), math.radians(90), 'desk', fm(M['red'], SKINW, M['hairK'], FACE['lipW'], legs=M['red']), dict(gender=0.0, age=0.35, weight=0.5), seat=F0 + 0.48, sleeves='short', skirt=True, cloth_push=0.014, hair_push=0.02); bun('woman', w, M['hairK'])

point('ceil', 0.0, 1.6, 4.0, 200, (1.0, 0.95, 0.72), r=0.25); point('lampP', 2.35, 2.4, F0 + 1.7, 25, (1.0, 0.55, 0.35), r=0.1)
area('street', -8, -5, 7, 5, 5, 300, (0.72, 0.84, 0.80))
world((0.012, 0.018, 0.024))
finish_scene('roomny', (-0.3, -2.7, 2.35), (0.3, 1.8, 2.15), 50, close=((0.0, -1.2, 2.3), (-1.0, 1.6, 2.0), 40))
