# 밤의 창문 (Night Windows, 1928) — 고가 열차에서 들여다본 모퉁이 방. 어두운 건물에 불 켜진 세 개의 창
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(fac='#1b2925', stone='#39413a', wall='#b7c79c', wallS='#a9b98e', floor='#6f7a4a', ceil='#d6dcb4', bed='#e8e6dc', pillow='#f4f2ea', head='#5a4030',
         rad='#8a8a7a', stand='#3a2c20', walk='#59665e', road='#1c2423', brick='#3b1f1a', green2='#16221f', win='#0b100f', slip='#cf6f78', hairR='#8a4a24', carpet='#7c4630')
M = M_(C, dict(fac='green', stone='plaster', wall='plaster', wallS='plaster', ceil='plaster', floor='plaster', walk='plaster', road='plaster', brick='brick', green2='green', head='wood'))
SHADE = mat('shade', '#e2502c', vary=0.0, emit=2.2); WARM = mat('warmwin', '#c9a560', vary=0.1, emit=0.7)
Y0, Y1 = 4.0, 7.3                     # 방의 바닥과 천장 높이 (2층)

# 길과 보도
box('road', -50, 50, -30, 2, -0.3, 0.0, M['road'], 'ground'); box('walk', -40, 40, -3, 2, 0, 0.14, M['walk'], 'ground')
# 어두운 건물: 창 셋을 뚫은 정면
box('lower', -16, 16, 2, 12, 0, Y0, M['fac'], 'shell'); box('upper', -16, 16, 2, 12, Y1, 15, M['fac'], 'shell'); box('cornice', -16.3, 16.3, 1.7, 12.3, 14.5, 15, M['stone'], 'shell')
for i, (a, b) in enumerate([(-16, -4.6), (-1.9, -1.3), (1.3, 1.9), (4.6, 16)]): box(f'pier{i}', a, b, 2, 2.4, Y0, Y1, M['fac'], 'shell')
box('sideL', -16, -4.6, 2.4, 12, Y0, Y1, M['fac'], 'shell'); box('sideR', 4.6, 16, 2.4, 12, Y0, Y1, M['fac'], 'shell')
box('sill', -5, 5, 1.75, 2.4, Y0 - 0.2, Y0, M['stone'], 'shell'); box('lintel', -5, 5, 1.8, 2.4, Y1, Y1 + 0.2, M['stone'], 'shell')
for i in range(8):                     # 아래층의 어두운 가게 창
    x = -14.5 + i * 3.9; box(f'shopw{i}', x, x + 2.8, 1.96, 2.0, 0.8, 3.2, M['win'], 'shell')
for i in range(7):                     # 위층의 꺼진 창
    x = -14 + i * 4.4; box(f'upw{i}', x, x + 1.3, 1.96, 2.0, 9.0, 11.6, M['win'], 'shell'); box(f'upws{i}', x - 0.12, x + 1.42, 1.9, 2.0, 8.86, 9.0, M['stone'], 'shell')
# 방 안: 연두색 벽, 침대, 방열기, 붉은 갓의 등
box('back', -4.6, 4.6, 7.0, 7.2, Y0, Y1, M['wall'], 'interior'); box('rfloor', -4.6, 4.6, 2.4, 7.0, Y0 - 0.05, Y0, M['floor'], 'interior'); box('rceil', -4.6, 4.6, 2.4, 7.0, Y1 - 0.05, Y1, M['ceil'], 'interior')
box('rL', -4.6, -4.54, 2.42, 7.0, Y0, Y1, M['wallS'], 'interior'); box('rR', 4.54, 4.6, 2.42, 7.0, Y0, Y1, M['wallS'], 'interior')
box('carpet', -2.6, 1.4, 3.2, 6.4, Y0, Y0 + 0.012, M['carpet'], 'interior')
box('bed', 1.6, 4.4, 4.6, 6.9, Y0, Y0 + 0.55, M['bed'], 'props', bevel=0.04); box('pillow', 3.4, 4.4, 6.2, 6.9, Y0 + 0.55, Y0 + 0.75, M['pillow'], 'props', bevel=0.05); box('headb', 1.6, 4.4, 6.9, 7.0, Y0, Y0 + 1.2, M['head'], 'props')
for i in range(6): box(f'rad{i}', -1.0 + i * 0.16, -0.9 + i * 0.16, 2.7, 2.9, Y0 + 0.1, Y0 + 0.8, M['rad'], 'props', bevel=0.01)
cyl('lampS', 2.8, 2.95, Y0, Y0 + 1.5, 0.02, M['stand'], 'props', seg=10); cyl('lampSh', 2.8, 2.95, Y0 + 1.5, Y0 + 1.95, 0.32, SHADE, 'props', r2=0.2)
box('dresser', -4.4, -3.2, 6.3, 6.95, Y0, Y0 + 0.95, M['head'], 'props', bevel=0.01)

# 등을 보이고 몸을 숙인 여인 (분홍 속옷 차림)
f = human('lady', (0.5, 3.7), math.pi, 'bend', fm(M['slip'], SKINW, M['hairR'], FACE['lipW']), dict(gender=0.0, age=0.4, weight=0.5), floor=Y0, sleeves='short', cloth_push=0.012, hair_push=0.02)
bun('lady', f, M['hairR'])

# 이웃 건물들 (어둠 속의 덩어리, 드문드문 켜진 창)
box('nbL', -44, -18, 2, 14, 0, 12, M['green2'], 'far'); box('nbR', 18, 44, 2, 14, 0, 17, M['brick'], 'far')
for i in range(5):
    for j in range(3):
        x = -42 + i * 4.8; z = 3.2 + j * 3.0; box(f'nlw{i}{j}', x, x + 1.4, 1.95, 2.0, z, z + 1.8, WARM if (i * 3 + j) % 7 == 2 else M['win'], 'far')
        x = 20 + i * 4.8; z = 3.6 + j * 4.2; box(f'nrw{i}{j}', x, x + 1.4, 1.95, 2.0, z, z + 2.0, WARM if (i * 2 + j) % 6 == 3 else M['win'], 'far')

point('room', 0.0, 4.6, 6.75, 190, (0.96, 0.98, 0.72), r=0.25); point('room2', -2.6, 5.0, 6.6, 60, (0.96, 0.98, 0.72), r=0.25)
point('redlamp', 2.8, 2.95, Y0 + 1.6, 26, (1.0, 0.45, 0.22), r=0.15)
area('street', -9, -3, 6, 4, 4, 700, (0.75, 0.86, 0.80)); area('street2', 10, -6, 9, 6, 6, 900, (0.6, 0.72, 0.78))
world((0.016, 0.026, 0.034))
finish_scene('nightwindows', (2.4, -6.5, 5.3), (0, 3.6, 5.7), 46, close=((0.9, 0.4, 5.6), (0.6, 4.7, 5.0), 40))
