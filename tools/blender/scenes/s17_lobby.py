# 호텔 로비 (Hotel Lobby, 1943) — 저녁의 호텔 로비를 조금 높은 곳에서 비스듬히 본다.
# 푸른 초록빛 벽, 짙은 나무 징두리 판, 밝은 바닥 위로 길게 뻗은 초록 양탄자가 뒤쪽의 짙은 청록 커튼 문간으로 이어진다.
# 왼쪽: 금빛 액자의 산 풍경화, 회색 안락의자 둘. 안쪽 의자에 붉은 원피스·검은 모피·검은 모자의 백발 노부인이 앉아 있고,
#       그 곁에 짙은 양복의 백발 노신사가 외투를 팔에 걸고 서 있다.
# 오른쪽: 기둥 둘과 아치를 얹은 마호가니 접수대, 그 뒤의 어두운 격자. 오른쪽 아래 앞: 파란 원피스의 금발 여인이 안락의자에 기대 다리를 뻗고 책을 읽는다.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(floor='#dedcd0', wall='#8eaaa2', wallS='#7c9890', wains='#4a2a1e', ceil='#d8e0d8', rug='#2e6a40', rugB='#b8a060', mahog='#5a2418', mahogD='#3a160e', grille='#1e2420',
         cur='#1e3e3a', curD='#14302c', frame='#b8943a', mtn='#6a7a8a', sky='#c8c8b8', chairG='#a8a8a0', chairGD='#8a8a84', chairB='#7a9ab0', chairBD='#5e7e94', door='#3a2418',
         suit='#1e2026', coat='#8a6a4a', red='#d0503c', fur='#141414', hatK='#181818', hairG='#d8d6cc', blue='#4a6a9a', blond='#e0c070', book='#ece6d6', lamp='#c8a050')
M = M_(C, dict(floor='plaster', wall='plaster', wallS='plaster', ceil='plaster', rug='green', mahog='wood', mahogD='wood', door='wood', chairG='plaster', chairB='plaster', cur='plaster'))
LIGHT = mat('ceilLight', '#f4f2e8', vary=0.0, emit=3.0); LAMPL = mat('deskLamp', '#ffe8b0', vary=0.0, emit=3.0)

X0, X1, Z0, Z1, H = -5.0, 6.0, -7.0, 5.0, 4.2
B('floor', X0, X1, -0.1, 0, Z0, Z1, M['floor'], 'ground'); B('ceil', X0, X1, H, H + 0.1, Z0, Z1, M['ceil'], 'interior')
B('ceilL', -3.0, 1.0, H - 0.04, H, -4.0, -1.0, LIGHT, 'interior')
B('wallL', X0 - 0.15, X0, 0, H, Z0, Z1, M['wall'], 'interior'); B('wainL', X0, X0 + 0.06, 0, 1.15, Z0, Z1, M['wains'], 'interior'); B('wainLT', X0, X0 + 0.1, 1.15, 1.22, Z0, Z1, M['mahogD'], 'interior')
# 뒷벽: 짙은 청록 커튼이 드리운 문간
B('backL', X0, -0.6, 0, H, Z0 - 0.15, Z0, M['wallS'], 'interior'); B('backR', 1.4, X1, 0, H, Z0 - 0.15, Z0, M['wallS'], 'interior'); B('backT', -0.6, 1.4, 2.8, H, Z0 - 0.15, Z0, M['wallS'], 'interior')
B('wainB', X0, -0.6, 0, 1.15, Z0, Z0 + 0.06, M['wains'], 'interior')
B('doorFr', -0.75, 1.55, 0, 2.95, Z0, Z0 + 0.12, M['door'], 'interior'); B('doorVoid', -0.6, 1.4, 0, 2.8, Z0 - 1.5, Z0 - 1.4, M['curD'], 'interior')
for j in range(5): B(f'cur{j}', -0.6 + j * 0.16, -0.44 + j * 0.16, 0, 2.8, Z0 + 0.05 + 0.03 * (j % 2), Z0 + 0.15 + 0.03 * (j % 2), M['cur' if j % 2 else 'curD'], 'interior', bevel=0.04)
for j in range(3): B(f'curR{j}', 0.95 + j * 0.15, 1.1 + j * 0.15, 0, 2.8, Z0 + 0.05, Z0 + 0.15, M['cur' if j % 2 else 'curD'], 'interior', bevel=0.04)
B('voidFl', -0.6, 1.4, 0, 0.01, Z0 - 1.4, Z0, M['wallS'], 'interior')
# 왼쪽 벽의 금빛 액자 산 풍경화
B('pfr', X0 + 0.02, X0 + 0.1, 1.7, 3.0, -4.3, -2.6, M['frame'], 'interior'); B('psky', X0 + 0.1, X0 + 0.12, 2.3, 2.85, -4.15, -2.75, M['sky'], 'interior')
B('pmtn', X0 + 0.1, X0 + 0.13, 1.85, 2.45, -4.15, -2.75, M['mtn'], 'interior')
# 맨 왼쪽 앞의 짙은 나무 문틀 기둥
B('postL', X0 + 0.1, X0 + 0.55, 0, H, 3.4, 3.9, M['mahogD'], 'props')
# 밝은 바닥을 가로지르는 긴 초록 양탄자 (앞 왼쪽 → 뒤 문간)
Q('rug', [(-3.2, 0.012, Z1), (-1.2, 0.012, Z1), (1.3, 0.012, Z0), (-0.4, 0.012, Z0)], M['rug'], 'props', 0.01)
# 회색 안락의자 (deg=0 이면 앉은 사람이 +z를 본다)
def armchair(name, x, z, deg, m, md):
    o = [box(name + 's', x - 0.45, x + 0.45, -z - 0.45, -z + 0.45, 0.14, 0.46, m, 'props', bevel=0.07), box(name + 'b', x - 0.45, x + 0.45, -z + 0.28, -z + 0.48, 0.46, 1.05, md, 'props', bevel=0.09)]
    for s_ in (-1, 1): o.append(box(name + f'a{s_}', x + s_ * 0.45 - 0.1, x + s_ * 0.45 + 0.1, -z - 0.45, -z + 0.48, 0.14, 0.7, md, 'props', bevel=0.07))
    for s_ in (-1, 1):
        for t_ in (-1, 1): o.append(box(name + f'l{s_}{t_}', x + s_ * 0.4 - 0.03, x + s_ * 0.4 + 0.03, -z + t_ * 0.4 - 0.03, -z + t_ * 0.4 + 0.03, 0, 0.14, M['mahogD'], 'props'))
    rot_z(o, (x, -z), deg)
armchair('chE', -4.0, -0.4, 72, M['chairG'], M['chairGD'])
armchair('chW', -3.1, -2.9, 58, M['chairG'], M['chairGD'])
armchair('chY', 3.9, 2.6, -105, M['chairB'], M['chairBD'])
# 오른쪽 접수대: 마호가니 계산대, 기둥 둘, 아치, 뒤의 어두운 격자
B('desk', 2.0, X1, 0, 1.2, -4.4, -3.2, M['mahog'], 'props'); B('deskT', 1.9, X1, 1.2, 1.3, -4.5, -3.1, M['mahogD'], 'props')
for i in range(4): B(f'dp{i}', 2.2 + i * 0.95, 2.95 + i * 0.95, 0.2, 1.0, -3.2, -3.17, M['mahogD'], 'props')
for x in (2.35, 3.05):
    CY(f'col{x}', x, 1.3, -3.4, 0.16, 2.3, M['mahog'], 'props', seg=16); B(f'cap{x}', x - 0.26, x + 0.26, 3.6, 3.85, -3.66, -3.14, M['mahogD'], 'props')
B('beam', 2.0, X1, 3.85, 4.2, -3.7, -3.1, M['mahog'], 'props'); Q('arch', [(3.3, 3.85, -3.12), (X1, 3.85, -3.12), (X1, 3.2, -3.12), (4.6, 3.2, -3.12)], M['mahog'], 'props', 0.1)
B('grille', 3.4, X1, 1.3, 3.2, -6.6, -6.5, M['grille'], 'interior')
for i in range(12): B(f'gb{i}', 3.45 + i * 0.2, 3.48 + i * 0.2, 1.3, 3.2, -6.5, -6.48, M['mahogD'], 'interior')
B('deskBack', 2.0, X1, 0, H, Z0, -6.6, M['wallS'], 'interior')
CY('lampP', 5.3, 1.3, -3.9, 0.03, 0.5, M['lamp'], 'props', seg=8); BL('lampS', 5.3, 1.9, -3.9, 0.18, LAMPL, 'props', 1, 0.7, 1)

# 노부인: 붉은 원피스, 검은 모피, 검은 모자, 백발
wife = human('wife', (-3.1, 2.9), math.radians(58), 'lap', fm(M['red'], SKINW, M['hairG'], FACE['lipW'], legs=SKINW), dict(gender=0.0, age=0.85, weight=0.55), seat=0.46, skirt=True, cloth_push=0.016)
fur = [ball('wife_fur', 0, 0, 0.0, 1.0, M['fur'], 'fig', 0.17, 0.15, 0.07)]; mpfb_fig.place(fur, wife['neck'] + wife['neckdir'] * -0.02, wife['neckdir']); mpfb_fig.attach(wife, fur, 'neck01')
cloche('wife', wife, M['hatK'])
# 노신사: 짙은 양복, 백발, 팔에 외투를 걸쳤다
man = human('man', (-1.7, 3.3), math.radians(22), 'stand', fm(M['suit'], SKIN, M['hairG']), dict(age=0.9, weight=0.5), floor=0.0, cloth_push=0.02, collar=True); collar('man', man)
cb = [box('man_coat', -0.12, 0.12, -0.08, 0.08, -0.45, 0.0, M['coat'], 'fig')]; c = man['neck'] + man['front'] * 0.12; cb[0].location = (c.x - 0.22, c.y, 0.95); mpfb_fig.attach(man, cb, 'spine03')
# 젊은 여인: 파란 원피스, 금발, 안락의자에 기대 다리를 뻗고 책을 읽는다
girl = human('girl', (3.9, -2.6), math.radians(-105), 'lounge', fm(M['blue'], SKINW, M['blond'], FACE['lipW'], legs=SKINW), dict(gender=0.0, age=0.28, weight=0.45), seat=0.46, skirt=True, sleeves='short', cloth_push=0.014, hair_push=0.02)
long_hair('girl', girl, M['blond'], parts=((-0.12, 0.03, 0.095),))
bk = [box('book', -0.11, 0.11, -0.075, 0.075, -0.012, 0.012, M['book'], 'fig')]; c = girl['neck'] + girl['front'] * 0.42; bk[0].location = (c.x, c.y, 0.82); bk[0].rotation_euler = (math.radians(-40), 0, math.radians(-105)); mpfb_fig.attach(girl, bk, 'spine03')

area('ceilA', -1.0, 2.5, H - 0.06, 4.0, 3.0, 700, (1.0, 0.98, 0.92)); area('ceilB', 3.5, 0.5, H - 0.06, 3.0, 3.0, 260, (1.0, 0.96, 0.88))
point('desk', 5.3, 3.9, 1.95, 30, (1.0, 0.9, 0.65), r=0.15)
world((0.03, 0.035, 0.035))
finish_scene('lobby', (3.4, -4.0, 2.0), (-1.6, 3.0, 1.0), 54, close=((0.2, -1.0, 1.5), (-2.4, 3.0, 1.0), 40))
