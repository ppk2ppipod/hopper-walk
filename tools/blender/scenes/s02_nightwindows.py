# 밤의 창문 (Night Windows, 1928) — 고가 열차에서 스치듯 내려다본 건물의 모퉁이. 어두운 갈색 벽에 좁고 긴 창 셋.
# 왼쪽 창(왼쪽 벽): 열린 창 밖으로 흰 커튼이 날린다 (커튼은 앱에서 움직인다).
# 가운데 창(깎인 모퉁이): 연노랑 벽, 초록 바닥, 붉은 침대 끝과 금빛 방열기, 오른쪽 문틀의 주황 띠. 분홍 속옷의 여인이 등을 보이며 몸을 숙였다 (창틀에 반쯤 가린다).
# 오른쪽 창(오른쪽 벽): 붉고 주황빛 등불에 물든 방.
# 창 아래로는 모퉁이를 따라 꺾이는 처마 턱이 내다 붙었고, 그 윗면에 창의 불빛이 떨어진다. 보는 사람은 창보다 조금 높은 곳에서 내려다본다.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(wall='#3a3028', wallD='#262019', hood='#34332c', ledge='#3e463c', ledgeT='#56604f', sash='#14171a', road='#141a19',
         cream='#e8dcaa', creamS='#d8cc98', green='#2f7a5c', ceil='#efe6c0', jamb='#d39a58', bed='#a8342a', bedD='#7a2620', rad='#c9a050',
         sideG='#c8cc9a', slip='#d9868a', hairD='#3a2a20', orange='#d86a2c', red='#b8321e')
M = M_(C, dict(wall='brick', wallD='brick', hood='plaster', ledge='plaster', ledgeT='plaster', cream='plaster', creamS='plaster', sideG='plaster', ceil='plaster', green='green', bed='wood', jamb='wood'))
LAMPR = mat('lampR', '#e0442a', vary=0.08, emit=3.0); GLOWO = mat('glowO', '#e88a3a', vary=0.08, emit=1.4)

FL, Z0, Z1, TOP = 3.8, 4.35, 7.0, 9.6          # 방 바닥, 창 아래·위, 벽 꼭대기
T = 0.3                                       # 벽 두께
L = 8.0                                       # 양쪽 벽 길이
s2 = math.sqrt(0.5)
A = (-1.1 - L * s2, L * s2); Bp = (-1.1, 0.0); Cp = (1.1, 0.0); D = (1.1 + L * s2, L * s2)
SEGS = [('L', A, -45, L, L - 1.2), ('M', Bp, 0, 2.2, 1.1), ('R', Cp, 45, L, 1.2)]     # (이름, 시작점, 방향각, 길이, 창 중심)
WW = 0.92

def seg(tag, P, deg, ln, wc):
    """한 면의 벽: 창 하나를 뚫고, 창틀(위아래 두 짝)과 돌 눈썹을 단다. 지역 좌표 x=벽을 따라, y=안쪽(+)."""
    x, y = P; o = []
    a0, a1 = wc - WW / 2, wc + WW / 2
    o += [box(tag + 'w0', x, x + a0, y, y + T, 0, TOP, M['wall'], 'shell'), box(tag + 'w1', x + a1, x + ln, y, y + T, 0, TOP, M['wall'], 'shell'),
          box(tag + 'w2', x + a0, x + a1, y, y + T, 0, Z0, M['wall'], 'shell'), box(tag + 'w3', x + a0, x + a1, y, y + T, Z1, TOP, M['wall'], 'shell')]
    # 창틀: 바깥 테두리와 가운데 가로대 (아래짝이 위로 열린 오르내리창)
    o += [box(tag + 'f0', x + a0, x + a0 + 0.07, y + 0.05, y + 0.12, Z0, Z1, M['sash'], 'shell'), box(tag + 'f1', x + a1 - 0.07, x + a1, y + 0.05, y + 0.12, Z0, Z1, M['sash'], 'shell'),
          box(tag + 'f2', x + a0, x + a1, y + 0.05, y + 0.12, Z1 - 0.07, Z1, M['sash'], 'shell'), box(tag + 'f3', x + a0, x + a1, y + 0.05, y + 0.12, Z0, Z0 + 0.07, M['sash'], 'shell'),
          box(tag + 'f4', x + a0, x + a1, y + 0.05, y + 0.14, (Z0 + Z1) / 2 - 0.05, (Z0 + Z1) / 2 + 0.04, M['sash'], 'shell')]
    # 창 위의 돌 눈썹과 쐐기돌, 창 아래 돌 턱
    o += [box(tag + 'h0', x + a0 - 0.3, x + a1 + 0.3, y - 0.12, y + 0.02, Z1 + 0.08, Z1 + 0.42, M['hood'], 'shell'), box(tag + 'h1', x + wc - 0.12, x + wc + 0.12, y - 0.15, y + 0.02, Z1 + 0.1, Z1 + 0.48, M['hood'], 'shell'),
          box(tag + 's0', x + a0 - 0.1, x + a1 + 0.1, y - 0.1, y + 0.05, Z0 - 0.12, Z0, M['hood'], 'shell')]
    rot_z(o, P, deg)
for t, P, deg, ln, wc in SEGS: seg(t, P, deg, ln, wc)

# 창 아래의 처마 턱: 모퉁이를 따라 꺾이며 내다 붙었다. 윗면은 조금 밝은 돌
def offs(k):
    """벽 바깥선을 바깥(-) 쪽으로 k만큼 민 꺾은선 (양 끝 + 두 모퉁이)."""
    c = k * math.tan(math.radians(22.5))
    return [(A[0] - k * s2, A[1] - k * s2), (Bp[0] - c, Bp[1] - k), (Cp[0] + c, Cp[1] - k), (D[0] + k * s2, D[1] - k * s2)]
out = offs(0.95); inn = [(p[0], p[1]) for p in offs(-0.05)]
poly('ledgeT', out + inn[::-1], 3.86, 3.98, M['ledgeT'], 'shell'); poly('ledge', out + inn[::-1], 3.45, 3.86, M['ledge'], 'shell')
o2 = offs(0.7); poly('ledgeB', o2 + inn[::-1], 3.0, 3.45, M['wallD'], 'shell')
box('road', -40, 40, -40, 1, -0.3, 0, M['road'], 'ground'); box('back', -60, 60, 12, 14, 0, 16, M['wallD'], 'far')

# 방: 모퉁이 안쪽을 채운 한 칸 (연노랑 벽, 초록 바닥)
ci = (1.1 - T * math.tan(math.radians(22.5)), T)
RB = 3.4
room = [(-ci[0], ci[1]), (ci[0], ci[1]), (ci[0] + (RB - T), RB), (-ci[0] - (RB - T), RB)]
poly('rfloor', room, FL - 0.05, FL, M['green'], 'interior'); poly('rceil', room, 7.3, 7.36, M['ceil'], 'interior')
box('rback', -ci[0] - (RB - T), ci[0] + (RB - T), RB, RB + 0.12, FL, 7.36, M['cream'], 'interior')
# 가운데 창 너머: 오른쪽 문틀의 주황 띠, 금빛 방열기, 붉은 침대 끝
box('jamb', 0.18, 0.42, RB - 0.04, RB, FL, 7.3, M['jamb'], 'interior'); box('jambS', 0.42, 0.8, RB - 0.03, RB, FL, 7.3, M['creamS'], 'interior')
for i in range(9): box(f'rad{i}', -0.85 + i * 0.1, -0.78 + i * 0.1, RB - 0.24, RB - 0.06, FL + 0.08, FL + 0.78, M['rad'], 'props', bevel=0.012)
box('radT', -0.88, 0.05, RB - 0.25, RB - 0.05, FL + 0.78, FL + 0.82, M['rad'], 'props')
box('bed', -2.4, -0.85, 1.6, RB - 0.3, FL, FL + 0.55, M['bed'], 'props', bevel=0.05); box('bedF', -0.92, -0.8, 1.6, RB - 0.3, FL, FL + 0.85, M['bedD'], 'props', bevel=0.02)
# 오른쪽 창 너머: 붉은 갓의 큰 등과 주황빛에 물든 칸막이
box('rpart', 2.0, 2.12, 1.6, RB, FL, 7.3, GLOWO, 'interior')
cx, cy = 2.6, 2.6
cyl('lampSt', cx, cy, FL, FL + 1.3, 0.025, M['sash'], 'props', seg=8); cyl('lampSh', cx, cy, FL + 1.3, FL + 1.85, 0.42, LAMPR, 'props', r2=0.28)
box('rwallR', 2.12, ci[0] + (RB - T), RB - 0.03, RB - 0.01, FL, 7.3, M['red'], 'interior')

# 분홍 속옷의 여인: 가운데 창의 오른쪽 끝, 등을 보이며 몸을 숙였다
f = human('lady', (0.22, 1.2), math.radians(135), 'bend', fm(M['slip'], SKINW, M['hairD'], FACE['lipW'], legs=SKINW), dict(gender=0.0, age=0.4, weight=0.6), floor=FL, sleeves='short', skirt=True, cloth_push=0.014, hair_push=0.02)
bun('lady', f, M['hairD'])

# 빛: 방의 천장등, 오른쪽 방의 붉은 등, 거리의 아주 옅은 빛
point('room', -0.4, 1.9, 7.0, 230, (1.0, 0.95, 0.75), r=0.3); point('roomL', -2.4, 2.4, 6.9, 90, (1.0, 0.95, 0.75), r=0.3)
point('red', cx, cy, FL + 1.55, 140, (1.0, 0.42, 0.18), r=0.2)
sun('moon', (0.2, 0.5, -0.84), 0.25, (0.6, 0.7, 0.8), angle=10)
world((0.035, 0.045, 0.05))
finish_scene('nightwindows', (0.5, -5.6, 7.6), (0.0, 0.6, 5.2), 42, close=((0.4, -2.6, 6.4), (0.4, 1.4, 4.9), 34))
