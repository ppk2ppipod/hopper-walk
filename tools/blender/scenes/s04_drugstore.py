# 드러그 스토어 (Drug Store, 1927) — 밤의 길모퉁이 약국. 길 건너에서 정면으로 본다.
# 가운데: 환히 불 켜진 진열창. 위에 'PRESCRIPTIONS DRUGS / EX-LAX' 남색 휘장, 안에는 푸른·분홍 천이 늘어지고 붉은·초록 유리 약병 구슬, 아래에 상자들.
# 그 위로 모퉁이까지 이어지는 짙은 간판 '184 SILBERS PHARMACY 184', 위층 창은 분홍빛. 왼쪽은 어두운 벽과 황갈색 문,
# 오른쪽은 기둥 하나가 받친 모퉁이 입구와 처마 밑의 둥근 등. 앞은 넓고 텅 빈 보도에 비스듬한 그림자.
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(4)

C = dict(walk='#a8aca0', curb='#6a7068', road='#3a4244', fac='#1a2028', facL='#2a3038', khaki='#b0a070', khakiD='#8a7a52', door='#b49a64', brick='#6a3a30', pinkW='#c89080',
         navy='#1e2c5a', sign='#1c2a24', cream='#e8e0c0', gold='#c9a85a', backW='#e8e4d0', shelf='#c8b890', blue='#5a78b8', pink='#d8706a', box='#7a90c0', boxW='#e8e4dc',
         pole='#5a5a48', dark='#151a1e', sideB='#1e242a')
M = M_(C, dict(walk='plaster', road='plaster', fac='plaster', facL='plaster', khaki='wood', door='wood', brick='brick', sign='green', backW='plaster', sideB='plaster'))
LIT = mat('litBack', '#eee6c8', vary=0.08, emit=1.5); REDG = mat('redGlobe', '#d8302a', vary=0.05, emit=1.6); GRNG = mat('grnGlobe', '#1e7a5a', vary=0.05, emit=1.4)
LAMP = mat('lampG', '#fff4d8', vary=0.0, emit=6.0); PINKL = mat('pinkL', '#d89a88', vary=0.06, emit=0.5)

FZ = -2.0                                   # 정면 벽의 위치
# 땅: 보도, 연석, 길
B('road', -60, 60, -0.3, 0, -60, 40, M['road'], 'ground'); B('walk', -40, 30, 0, 0.14, FZ, 6.0, M['walk'], 'ground'); B('curb', -40, 30, 0, 0.16, 5.9, 6.1, M['curb'], 'ground')
B('walkS', 6.6, 30, 0, 0.14, -40, FZ, M['walk'], 'ground')
# 건물 몸통: 아래층 정면(어두운 남색), 위층 붉은 벽돌과 분홍빛 창
B('facL', -14, -3.3, 0, 4.6, FZ - 6, FZ, M['fac'], 'shell'); B('bulk', -3.3, 2.9, 0, 0.9, FZ - 6, FZ, M['fac'], 'shell')
B('upper', -14, 6.6, 4.6, 14, FZ - 6, FZ + 0.05, M['brick'], 'shell')
for i in range(6):
    x = -12.6 + i * 3.4; B(f'uw{i}', x, x + 1.4, 5.7, 8.0, FZ + 0.05, FZ + 0.08, PINKL if i % 2 else M['pinkW'], 'shell')
# 왼쪽: 황갈색 기둥 띠와 아치 판을 댄 문
for x in (-13.4, -9.6, -4.0): B(f'pil{x}', x, x + 0.5, 0, 4.6, FZ, FZ + 0.12, M['khakiD'], 'shell')
B('door', -11.2, -9.9, 0.15, 3.3, FZ, FZ + 0.06, M['door'], 'shell'); B('doorA', -11.0, -10.1, 1.8, 3.0, FZ + 0.06, FZ + 0.09, M['khaki'], 'shell'); B('doorB', -11.0, -10.1, 0.4, 1.5, FZ + 0.06, FZ + 0.09, M['khaki'], 'shell')
B('transom', -11.2, -9.9, 3.4, 4.0, FZ, FZ + 0.06, M['facL'], 'shell'); B('lsign', -14, -6.6, 4.0, 4.55, FZ, FZ + 0.1, M['khakiD'], 'shell')
# 가운데 진열창: 창 구멍 너머 밝은 진열 공간
B('winTop', -3.3, 2.9, 3.6, 4.6, FZ - 0.3, FZ, M['fac'], 'shell')
B('dBack', -3.2, 2.8, 0.9, 3.6, FZ - 2.6, FZ - 2.5, LIT, 'interior'); B('dFloor', -3.2, 2.8, 0.88, 0.92, FZ - 2.5, FZ - 0.2, M['shelf'], 'interior')
B('dSideL', -3.3, -3.2, 0.9, 3.6, FZ - 2.6, FZ, M['shelf'], 'interior'); B('dSideR', 2.8, 2.9, 0.9, 3.6, FZ - 2.6, FZ, LIT, 'interior')
B('dShelf', -2.2, 1.4, 2.0, 2.06, FZ - 2.5, FZ - 2.2, M['shelf'], 'interior'); B('dShelf2', -2.2, 1.4, 2.8, 2.86, FZ - 2.5, FZ - 2.2, M['shelf'], 'interior')
for i in range(14): x = -2.1 + i * 0.25; B(f'bot{i}', x, x + 0.1, 2.06, 2.3 + R.random() * 0.15, FZ - 2.45, FZ - 2.35, M[('gold', 'boxW', 'box')[i % 3]], 'props')
# 늘어진 천: 푸른 천과 분홍 천이 위에서 V자로 드리운다
for i, (x, m) in enumerate([(-2.5, 'blue'), (-1.2, 'blue'), (-0.1, 'pink'), (1.0, 'blue'), (2.2, 'blue')]):
    Q(f'drape{i}', [(x - 0.55, 3.6, FZ - 0.5), (x + 0.55, 3.6, FZ - 0.5), (x + 0.05, 1.7, FZ - 0.55), (x - 0.05, 1.7, FZ - 0.55)], M[m], 'props', 0.02)
Q('swag', [(-3.2, 3.6, FZ - 0.25), (2.8, 3.6, FZ - 0.25), (2.8, 3.25, FZ - 0.3), (-3.2, 3.25, FZ - 0.3)], M['blue'], 'props', 0.02)
# 붉은·초록 유리 구슬 약병 (위가 뾰족한 등불 모양)
for nm, x, m in (('red', -2.55, REDG), ('grn', 2.15, GRNG)):
    BL(nm + 'G', x, 2.05, FZ - 0.4, 0.2, m, 'props', 1, 1.35, 1); CY(nm + 'T', x, 2.3, FZ - 0.4, 0.09, 0.22, M['gold'], 'props', seg=10, r2=0.02)
# 진열 상자들
for i in range(9):
    x = -2.6 + i * 0.6; h = 0.25 + R.random() * 0.35; B(f'box{i}', x, x + 0.45, 0.92, 0.92 + h, FZ - 1.1 - R.random() * 0.6, FZ - 0.7, M['boxW' if i % 3 == 1 else 'box'], 'props')
# 남색 휘장과 글씨
B('banner', -3.3, 2.9, 3.6, 4.55, FZ, FZ + 0.06, M['navy'], 'shell')
text3d('t1', 'PRESCRIPTIONS  DRUGS', (-2.7, -(FZ + 0.07), 4.12), 5.0, 0.3, M['cream'], 'shell')
text3d('t2', 'EX-LAX', (-1.0, -(FZ + 0.07), 3.72), 1.8, 0.3, M['cream'], 'shell')
# 위의 긴 간판: 모퉁이까지 이어지고 끝은 비스듬히 꺾인다
B('signB', -3.7, 6.2, 4.65, 5.45, FZ + 0.06, FZ + 0.3, M['sign'], 'shell'); B('signT', -3.7, 6.2, 5.4, 5.48, FZ + 0.06, FZ + 0.34, M['khakiD'], 'shell')
Q('signE', [(6.2, 4.65, FZ + 0.3), (6.9, 4.65, FZ - 0.6), (6.9, 5.45, FZ - 0.6), (6.2, 5.45, FZ + 0.3)], M['sign'], 'shell', 0.06)
text3d('t3', '184  SILBERS  PHARMACY  184', (-3.3, -(FZ + 0.31), 4.86), 9.1, 0.42, M['gold'], 'shell')
# 오른쪽 모퉁이 입구: 옆 진열창, 기둥, 처마와 둥근 등
B('sideWin', 2.9, 3.0, 0.9, 3.6, FZ - 4.5, FZ, LIT, 'interior'); B('cornerF', 3.0, 6.6, 0, 0.12, FZ - 4.5, FZ, M['walk'], 'ground')
B('backC', 3.0, 6.6, 0, 4.6, FZ - 4.6, FZ - 4.5, M['facL'], 'shell'); B('roofC', 2.9, 6.6, 4.6, 4.7, FZ - 4.5, FZ + 0.3, M['fac'], 'shell')
CY('pole', 6.0, 0.14, FZ + 0.0, 0.1, 4.5, M['pole'], 'shell', seg=12); CY('poleB', 6.0, 0.14, FZ, 0.16, 0.2, M['pole'], 'shell', seg=12)
BL('lamp', 4.2, 4.35, FZ - 0.4, 0.2, LAMP, 'props', 1, 0.8, 1); point('lampL', 4.2, -(FZ - 0.4), 4.1, 160, (1.0, 0.95, 0.82), r=0.15)
# 오른쪽 길 건너 뒤편의 어두운 건물들
B('sideBld', 8.5, 40, 0, 16, -50, -6, M['sideB'], 'far')
for i in range(6):
    for j in range(3): B(f'sbw{i}{j}', 8.44, 8.5, 1.4 + j * 3.6, 3.2 + j * 3.6, -8 - i * 4.4, -6.8 - i * 4.4, M['dark'], 'far')

# 빛: 진열창 안의 밝은 등, 모퉁이 위 가로등(보도에 비스듬한 그림자), 옅은 달빛
area('disp', -0.2, -(FZ - 1.3), 3.55, 5.2, 2.2, 380, (1.0, 0.97, 0.88))
point('street', 18, -14, 9, 2600, (0.82, 0.88, 0.95), r=0.6)
sun('moon', (-0.3, 0.6, -0.75), 0.9, (0.62, 0.72, 0.86), angle=3)
world((0.03, 0.04, 0.05))
finish_scene('drugstore', (0.8, -11.0, 1.7), (1.0, 2.0, 2.7), 38, close=((-0.2, -5.0, 2.0), (-0.2, 2.6, 2.4), 32))
