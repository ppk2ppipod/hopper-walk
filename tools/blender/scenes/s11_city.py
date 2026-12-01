# 도시 (The City, 1927) — 높은 곳에서 내려다본 광장 모퉁이. 망사르드 지붕의 크림색 건물과 붉은 연립주택의 줄
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(11)

C = dict(road='#8a8a80', lawn='#6a8450', path='#c4bfa2', walk='#b4b2a2', cream='#d9cfa4', creamT='#b8ae88', slate='#3a4248', slateT='#2c3238', win='#1a2226', chim='#8c3b2a',
         r0='#8c3b2a', r1='#93402e', r2='#7a3426', r3='#9a4a34', rT='#c9c0a0', rC='#6e2c22', b0='#9a6a3c', b1='#8a8474', b2='#a8825a', b3='#7a4a3a', perch='#8a8474',
         tr1='#3f5a3a', tr2='#4a6a42', trunk='#3a2c22', suit='#1c1c20', dress='#3a3038', hat='#2a2430')
M = M_(C, dict(road='plaster', lawn='green', path='plaster', walk='plaster', cream='plaster', r0='brick', r1='brick', r2='brick', r3='brick', b0='plaster', b1='plaster', b2='plaster', b3='brick', slate='plaster'))
B('road', -180, 180, -0.3, 0, -160, 80, M['road'], 'ground')
# 공원 모퉁이: 잔디와 길, 나무
B('lawn', -60, -8, 0, 0.1, 2, 60, M['lawn'], 'ground'); Q('pathA', [(-60, 0.12, 14), (-8, 0.12, 30), (-8, 0.12, 34), (-60, 0.12, 18)], M['path'], 'ground'); Q('pathB', [(-34, 0.12, 2), (-30, 0.12, 2), (-18, 0.12, 60), (-22, 0.12, 60)], M['path'], 'ground')
for i in range(16): TREE(f'tr{i}', -56 + R.random() * 44, 5 + R.random() * 50, 3 + R.random() * 2, 6 + R.random() * 3, M['tr1' if i % 2 else 'tr2'], M['trunk'], 'props')
B('walk', -64, 70, 0, 0.14, -3, 2, M['walk'], 'ground')
# 망사르드 지붕을 인 크림색 큰 건물
block('big', -30, -6, -24, -4, 20, M['cream'], 'z+ x+ x-', M['win'], M['creamT'], 'shell', bay=2.6, cornice=M['creamT'])
Q('mA', [(-30.3, 20, -3.7), (-5.7, 20, -3.7), (-7.5, 25, -6.5), (-28.5, 25, -6.5)], M['slate'], 'shell'); Q('mB', [(-5.7, 20, -3.7), (-5.7, 20, -24.3), (-7.5, 25, -21.5), (-7.5, 25, -6.5)], M['slate'], 'shell')
Q('mC', [(-30.3, 20, -3.7), (-30.3, 20, -24.3), (-28.5, 25, -21.5), (-28.5, 25, -6.5)], M['slate'], 'shell'); Q('mD', [(-30.3, 20, -24.3), (-5.7, 20, -24.3), (-7.5, 25, -21.5), (-28.5, 25, -21.5)], M['slate'], 'shell')
B('mTop', -28.5, -7.5, 25, 25.2, -21.5, -6.5, M['slateT'], 'shell')
x = -27.0; i = 0
while x < -8: B(f'dorm{i}', x, x + 1.4, 21, 23.2, -4.9, -4.3, M['cream'], 'shell'); B(f'dormW{i}', x + 0.25, x + 1.15, 21.3, 22.8, -4.3, -4.26, M['win'], 'shell'); x += 3.4; i += 1
for i, x in enumerate((-25, -17, -11)): B(f'chim{i}', x, x + 1.2, 25, 28, -15, -13.8, M['chim'], 'shell')
# 붉은 연립주택의 줄과 평평한 지붕들
x = -2.0; i = 0
while x < 64:
    w = 7 + R.random() * 3; h = 12 + (i % 3)
    block(f'row{i}', x, x + w, -22, -4, h, M[f'r{i % 4}'], 'z+', M['win'], M['rT'], 'shell', bay=2.3, cornice=M['rC']); B(f'rch{i}', x + 1, x + 2, h, h + 2, -18, -17, M['rC'], 'shell'); x += w + 0.1; i += 1
for i, (x0, x1, z0, z1, h, c) in enumerate([(-62, -36, -24, -4, 14, 'b0'), (-62, -34, -58, -32, 18, 'b1'), (-28, -2, -60, -32, 15, 'r0'), (4, 34, -58, -30, 22, 'b2'), (40, 70, -60, -30, 16, 'b3'), (-20, 20, -96, -68, 28, 'b1'), (28, 64, -100, -68, 24, 'b0'), (-70, -30, -100, -66, 20, 'b3')]):
    block(f'bg{i}', x0, x1, z0, z1, h, M[c], 'z+ x+', M['win'], M['rT'], 'far', bay=3.2)
B('perch', -12, 12, 23.6, 24, 34, 42, M['perch'], 'far')            # 내려다보는 높은 자리

a = human('walkA', (-20.0, 0.4), math.radians(90), 'stand', fm(M['suit']), dict(age=0.5), floor=0.14, cloth_push=0.02, collar=True); fedora('walkA', a, M['hat']); a['obj'].visible_shadow = False
b = human('walkB', (26.0, -0.8), math.radians(-90), 'stand', fm(M['dress'], SKINW, HAIRD, FACE['lipW']), dict(gender=0.0, age=0.45), floor=0.14, skirt=True, cloth_push=0.016); cloche('walkB', b, M['hat']); b['obj'].visible_shadow = False

sun('sun', (-0.5, 0.62, -0.6), 3.6, (1.0, 0.95, 0.84), angle=1.5)
world((0.55, 0.63, 0.72), 0.9)
finish_scene('city', (0, -36, 24 + 1.6), (-12, 4, 6), 52)
