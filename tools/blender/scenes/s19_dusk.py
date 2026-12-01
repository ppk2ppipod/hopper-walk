# 해 질 녘의 집 (House at Dusk, 1935) — 해가 진 직후, 석회석 아파트의 위층. 몇몇 창에만 불이 켜졌고, 한 창가에 여인이 기대어 밖을 내다본다.
# 오른쪽 아래로는 공원으로 오르는 돌계단과 막 켜진 가로등, 지붕 너머로 검은 숲과 아직 푸른 하늘이 남아 있다.
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(19)

C = dict(land='#2a3028', st='#a8a48e', sd='#8a8672', win='#1a2426', shG='#6a7a5a', shB='#b8b08a', chim='#6e2c22', step='#8a8672', park='#3a4a34', wall='#7a7664', pole='#1c3a30',
         t1='#18261c', t2='#1c2e22', t3='#142018', trunk='#1a1a18', blouse='#c8b8a0', hairW='#3a2a20', room='#c89c58')
M = M_(C, dict(land='green', st='plaster', sd='plaster', step='plaster', park='green', t1='green', t2='green', t3='green', room='plaster'))
LIT = [mat('litA', '#d8bc62', vary=0.04, emit=2.2), mat('litB', '#c8a850', vary=0.04, emit=2.0), mat('litC', '#e0c878', vary=0.04, emit=2.4), mat('litD', '#b89848', vary=0.04, emit=1.8)]
SHL = mat('shL', '#dccd88', vary=0.03, emit=1.6)
GLOBE = mat('globe', '#fff0b0', vary=0.0, emit=6.0)
B('land', -150, 150, -0.3, 0, -120, 90, M['land'], 'ground')
# 석회석 아파트: 위 두 층의 창, 처마, 지붕 위 굴뚝
H0, H1 = -21 + 28 / 9 * 5, -21 + 28 / 9 * 6                         # 여섯째 창 칸: 벽을 뚫어 방을 들여다보게 한다
HX0, HX1, HY0, HY1 = (H0 + H1) / 2 - 0.75, (H0 + H1) / 2 + 0.75, 13.2, 15.8
B('bldgL', -22, HX0, 0, 18, -14, -2, M['st'], 'shell'); B('bldgR', HX1, 8, 0, 18, -14, -2, M['st'], 'shell')
B('bldgD', HX0, HX1, 0, HY0, -14, -2, M['st'], 'shell'); B('bldgU', HX0, HX1, HY1, 18, -14, -2, M['st'], 'shell')
ROOM = mat('roomW', '#d8b468', vary=0.05, emit=1.2)
B('rBack', HX0 - 1.5, HX1 + 1.5, 12.3, 16.2, -4.4, -4.3, ROOM, 'interior'); B('rFloor', HX0 - 1.5, HX1 + 1.5, 12.2, 12.3, -4.3, -2.05, M['sd'], 'interior')
B('rL', HX0 - 0.02, HX0, HY0, HY1, -4.3, -2.0, ROOM, 'interior'); B('rR', HX1, HX1 + 0.02, HY0, HY1, -4.3, -2.0, ROOM, 'interior')
TOP = [None, 0, None, None, 1, 2, None, 3, None]
TSH = [('shG', 0.5), ('L', 0.4), None, ('shB', 0.7), None, ('L', 0.3), ('shG', 0.3), None, ('shB', 0.5)]
step = 28 / 9
for row, y0 in enumerate((13.2, 8.6)):
    for i in range(9):
        c = -21 + step * (i + 0.5); lit = (LIT[TOP[i]] if TOP[i] is not None else None) if row == 0 else (LIT[3] if i == 3 else None)
        if not (row == 0 and i == 5): B(f'w{row}{i}', c - 0.75, c + 0.75, y0, y0 + 2.6, -2, -1.94, lit or M['win'], 'shell')
        B(f'ws{row}{i}', c - 0.89, c + 0.89, y0 - 0.16, y0, -2, -1.86, M['sd'], 'shell'); B(f'wh{row}{i}', c - 0.85, c + 0.85, y0 + 2.6, y0 + 2.74, -2, -1.9, M['sd'], 'shell')
        sh = TSH[i] if row == 0 else None
        if sh and not (row == 0 and i == 5): B(f'wd{row}{i}', c - 0.75, c + 0.75, y0 + 2.6 * (1 - sh[1]), y0 + 2.6, -1.94, -1.92, SHL if sh[0] == 'L' else M[sh[0]], 'shell')
for i in range(3):
    c = -13 + 10 / 3 * (i + 0.5); B(f'wx{i}', 8, 8.06, 13.2, 15.8, c - 0.75, c + 0.75, LIT[1] if i == 1 else M['win'], 'shell')
B('corn', -22.5, 8.5, 17.2, 18, -14.5, -1.4, M['sd'], 'shell'); B('fr', -22.3, 8.3, 16.6, 17.2, -14.3, -1.7, M['st'], 'shell')
x = -22.0; i = 0
while x < 8: B(f'dent{i}', x, x + 0.3, 16.2, 16.6, -2, -1.75, M['sd'], 'shell'); x += 0.7; i += 1
B('belt', -22.2, 8.2, 12.4, 12.7, -2, -1.8, M['sd'], 'shell')
for i, x in enumerate((-18, -8, 2)): B(f'chim{i}', x, x + 1.6, 18, 20.4, -9, -7.6, M['chim'], 'shell')
# 불 켜진 창가에 기대 밖을 내다보는 여인 (창 안쪽의 방은 노랗게 빛난다)
# 오른쪽: 공원으로 오르는 돌계단, 축대, 가로등
for i in range(12): B(f'st{i}', 12 + i * 0.9, 12.9 + i * 0.9, 0, 0.4 + i * 0.62, -12, -4, M['step'], 'shell')
B('park', 22.8, 80, 0, 7.8, -60, 10, M['park'], 'far'); B('pwall', 11.6, 12, 0, 1.2, -12, -4, M['wall'], 'shell')
CY('lpole', 17, 3.4, -3.4, 0.07, 5.2, M['pole'], 'props', seg=8); BL('lglobe', 17, 8.9, -3.4, 0.32, GLOBE, 'props'); point('lampL', 17, 3.4, 8.5, 260, (1.0, 0.92, 0.66), r=0.3)
# 지붕 너머로 솟은 검은 숲
for i in range(46): TREE(f'tr{i}', -70 + R.random() * 150, -20 - R.random() * 50, 6 + R.random() * 4, 14 + R.random() * 6, M[('t1', 't2', 't3')[i % 3]], M['trunk'])
for i in range(12): TREE(f'tp{i}', 26 + R.random() * 50, -40 + R.random() * 46, 4 + R.random() * 3, 13 + R.random() * 4, M['t2'], M['trunk'])

c5 = -21 + step * 5.5                                           # 불 켜진 여섯째 창: 여인이 창턱에 팔을 얹고 몸을 내민다
w = human('woman', (c5, 2.3), 0.0, 'counter', fm(M['blouse'], SKINW, M['hairW'], FACE['lipW']), dict(gender=0.0, age=0.4, weight=0.5), floor=12.42, sleeves='short', cloth_push=0.014, hair_push=0.02); bun('woman', w, M['hairW'])
point('roomL', c5, 3.6, 15.6, 120, (1.0, 0.88, 0.6), r=0.2)

sun('dusk', (0.3, 0.6, -0.25), 0.25, (0.55, 0.62, 0.8), angle=20)
world((0.16, 0.22, 0.32), 0.9)
finish_scene('dusk', (-2, -19, 11.0), (-4, 2, 13.5), 50, close=((-3.6, -8, 14.2), (-3.9, 2.0, 13.9), 30))
