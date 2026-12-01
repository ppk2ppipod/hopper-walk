# 뉴욕의 방 (Room in New York, 1932) — 밤, 밖에서 들여다본 창. 신문 읽는 남자와 피아노 건반 하나를 누르는 여인
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(road='#1c2423', walk='#59665e', fac='#232826', stone='#3a423b', wall='#cbc47c', wallS='#bdb672', floor='#6a5a3a', ceil='#e4dfb8', door='#7a4a2a', doorP='#5a3620', frame='#3a2a20', pic1='#7a8a6a', pic2='#8a6a4a',
         arm='#7a2e26', tableT='#e8e4d4', tableL='#4a3020', piano='#3a2418', keys='#f0ece0', pianoD='#2a1a12', stool='#3a2418', vest='#2a2c30', shirt='#c4bda6', red='#b8322a', hairK='#2a1c18', paper='#e6e1cc')
M = M_(C, dict(road='plaster', walk='plaster', fac='plaster', stone='plaster', wall='plaster', wallS='plaster', ceil='plaster', floor='wood', door='wood', piano='wood', arm='plaster'))
F0, Y1 = 1.1, 4.3
B('road', -60, 60, -0.3, 0, -20, 40, M['road'], 'ground'); B('walk', -30, 30, 0, 0.14, 0, 4, M['walk'], 'ground')
# 어두운 석조 건물, 그 한가운데 밝게 열린 창
B('fLow', -20, 20, 0, F0, -8, 0, M['fac'], 'shell'); B('fUp', -20, 20, Y1, 14, -8, 0, M['fac'], 'shell'); B('fL', -20, -2.8, F0, Y1, -8, 0, M['fac'], 'shell'); B('fR', 2.8, 20, F0, Y1, -8, 0, M['fac'], 'shell')
B('sill', -3.2, 3.2, F0 - 0.25, F0, -0.1, 0.35, M['stone'], 'shell'); B('lintel', -3.2, 3.2, Y1, Y1 + 0.3, -0.1, 0.3, M['stone'], 'shell')
for i, x in enumerate((-3.05, 2.75)): B(f'jamb{i}', x, x + 0.3, F0, Y1, 0, 0.25, M['stone'], 'shell')
for i in range(8):
    x = -18.5 + i * 4.9
    if abs(x + 0.6) > 4: B(f'ow{i}', x, x + 1.3, 6.2, 8.4, 0, 0.05, M['pane'] if 'pane' in M else M['fac'], 'shell')
# 방
B('back', -2.8, 2.8, F0, Y1, -5.2, -5, M['wall'], 'interior'); B('sL', -2.78, -2.72, F0, Y1, -5, -0.02, M['wallS'], 'interior'); B('sR', 2.72, 2.78, F0, Y1, -5, -0.02, M['wallS'], 'interior')   # 바깥 벽면과 겹치지 않게 안쪽으로
B('rfloor', -2.8, 2.8, F0 + 0.01, F0 + 0.04, -5, -0.02, M['floor'], 'interior'); B('rceil', -2.8, 2.8, Y1 - 0.08, Y1 - 0.03, -5, -0.02, M['ceil'], 'interior')
B('door', -0.55, 0.55, F0, F0 + 2.4, -5, -4.94, M['door'], 'interior'); B('doorP', -0.4, 0.4, F0 + 0.3, F0 + 2.1, -4.94, -4.92, M['doorP'], 'interior')
B('p1', -2.3, -1.3, F0 + 1.5, F0 + 2.3, -5, -4.95, M['frame'], 'props'); B('p1i', -2.2, -1.4, F0 + 1.6, F0 + 2.2, -4.95, -4.93, M['pic1'], 'props'); B('p2', 1.3, 2.2, F0 + 1.6, F0 + 2.3, -5, -4.95, M['frame'], 'props'); B('p2i', 1.4, 2.1, F0 + 1.7, F0 + 2.2, -4.95, -4.93, M['pic2'], 'props')
# 붉은 안락의자, 둥근 탁자, 피아노와 의자
B('armS', -2.1, -1.3, F0, F0 + 0.42, -2.7, -1.9, M['arm'], 'props', bevel=0.04); B('armB', -2.3, -2.02, F0 + 0.42, F0 + 1.05, -2.7, -1.9, M['arm'], 'props', bevel=0.04)
B('armL', -2.1, -1.3, F0 + 0.42, F0 + 0.64, -2.86, -2.7, M['arm'], 'props', bevel=0.03); B('armR', -2.1, -1.3, F0 + 0.42, F0 + 0.64, -1.9, -1.74, M['arm'], 'props', bevel=0.03)
CY('tableT', 0, F0 + 0.7, -2.6, 0.5, 0.05, M['tableT'], 'props', seg=32); CY('tableL', 0, F0, -2.6, 0.06, 0.7, M['tableL'], 'props', seg=10)
B('piano', 2.0, 2.7, F0, F0 + 1.3, -3.6, -1.9, M['piano'], 'props'); B('keys', 1.82, 2.0, F0 + 0.72, F0 + 0.78, -3.5, -2.0, M['keys'], 'props'); B('keyB', 1.8, 2.0, F0 + 0.6, F0 + 0.72, -3.6, -1.9, M['pianoD'], 'props'); B('sheet', 2.0, 2.04, F0 + 0.95, F0 + 1.25, -3.0, -2.5, M['keys'], 'props')
CY('stool', 1.3, F0, -2.75, 0.18, 0.46, M['stool'], 'props', seg=16)

man = human('man', (-1.72, 2.3), math.radians(90), 'read', fm(M['vest'], SKIN, HAIRD, legs=M['vest']), dict(age=0.5, weight=0.55), seat=F0 + 0.44, cloth_push=0.018, collar=True); collar('man', man)
pp = [box('paper', -0.17, 0.17, -0.004, 0.004, -0.2, 0.2, M['paper'], 'fig')]
c = man['neck'] + man['front'] * 0.36; pp[0].location = (c.x, c.y, F0 + 0.98); pp[0].rotation_euler = (math.radians(28), 0, math.radians(90)); mpfb_fig.attach(man, pp, 'spine03')
w = human('woman', (1.3, 2.75), math.radians(72), 'desk', fm(M['red'], SKINW, M['hairK'], FACE['lipW']), dict(gender=0.0, age=0.38, weight=0.5), seat=F0 + 0.48, sleeves='short', cloth_push=0.014, hair_push=0.02); bun('woman', w, M['hairK'])

point('ceil', 0.0, 2.4, 3.95, 180, (1.0, 0.95, 0.72), r=0.25)
area('street', -8, -5, 7, 5, 5, 600, (0.72, 0.84, 0.80))
world((0.012, 0.018, 0.024))
finish_scene('roomny', (0.4, -3.8, 2.5), (0, 2.5, 2.55), 48, close=((0.2, -0.6, 2.6), (0, 2.6, 2.3), 44))
