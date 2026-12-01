# 주유소 (Gas, 1940) — 해 질 녘 숲 가의 외딴 주유소. 불 밝힌 붉은 주유기 셋과 홀로 일하는 주인
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(9)

C = dict(land='#2a3a2c', road='#6a6458', lot='#7a7262', grassA='#b08a3c', grassB='#a8823a', bl1='#c09a44', bl2='#a8782e', white='#dedccc', roofA='#9a3428', roofB='#7a2a22', trim='#b03a2c', chim='#8a2c24',
         pump='#b8322a', pumpD='#8a2620', dial='#f0ecd8', hose='#3a3a38', isle='#9a9484', pole='#e4e2d4', red='#c8382a', t1='#16261e', t2='#1c3026', t3='#12201a', shirt='#c4bda6', pants='#34343c', hairG='#6a5a4a')
M = M_(C, dict(land='green', road='plaster', lot='plaster', white='plaster', roofA='plaster', roofB='plaster', t1='green', t2='green', t3='green'))
GLOBE = mat('globe', '#fff6dc', vary=0.0, emit=3.5); WINL = mat('winl', '#f4eab0', vary=0.05, emit=2.2); SIGN = mat('signw', '#f4f0e0', vary=0.0, emit=1.4)
B('land', -150, 150, -0.3, 0, -150, 90, M['land'], 'ground')
# 숲으로 휘어 들어가는 길과 마른 풀
B('road', -14, -4, 0, 0.03, -120, 60, M['road'], 'ground'); B('lot', -4, 14, 0, 0.04, -9, 8, M['lot'], 'ground'); B('grassA', -18, -14, 0, 0.5, -120, 60, M['grassA'], 'ground'); B('grassB', -4, -2.6, 0, 0.3, -120, -9, M['grassB'], 'ground')
for i in range(150):
    x = -18.5 + R.random() * 4.5; z = -40 + R.random() * 70; h = 0.5 + R.random() * 0.7; B(f'bl{i}', x, x + 0.07, 0, h, z, z + 0.07, M['bl1' if R.random() < 0.5 else 'bl2'], 'props')
# 흰 판잣집 주유소와 붉은 지붕, 불 켜진 창
B('house', 7, 13.5, 0, 3.2, -7.5, -1.5, M['white'], 'shell'); gable('roof', 7, 13.5, -7.5, -1.5, 3.2, 1.7, M['roofA'], M['roofB'], M['white'])
B('win1', 8, 10.4, 1.0, 2.5, -1.5, -1.44, WINL, 'shell'); B('mull', 9.17, 9.23, 1.0, 2.5, -1.44, -1.4, M['white'], 'shell'); B('win2', 6.94, 7, 1.0, 2.5, -5.6, -3.4, WINL, 'shell'); B('door', 11.2, 12.4, 0.1, 2.5, -1.5, -1.44, WINL, 'shell')
B('trim', 6.4, 14, 3.1, 3.3, -1.2, -1.0, M['trim'], 'shell'); CY('chim', 10.2, 4.7, -4.5, 0.3, 1.0, M['chim'], 'shell', seg=10)
# 붉은 주유기 셋: 흰 유리 구슬을 인 채 불빛 아래 서 있다
for i, x in enumerate((-0.5, 1.6, 3.7)):
    B(f'pump{i}', x - 0.3, x + 0.3, 0.14, 1.9, 0.2, 0.75, M['pump'], 'props', bevel=0.03); B(f'pumpT{i}', x - 0.34, x + 0.34, 1.9, 2.0, 0.16, 0.79, M['pumpD'], 'props'); B(f'dial{i}', x - 0.2, x + 0.2, 1.1, 1.6, 0.75, 0.77, M['dial'], 'props')
    BL(f'globe{i}', x, 2.3, 0.48, 0.3, GLOBE, 'props', 1, 1.05, 0.5); CY(f'hose{i}', x + 0.36, 0.4, 0.48, 0.03, 1.2, M['hose'], 'props', seg=8)
    point(f'pl{i}', x, -0.48 - 0.9, 2.5, 130, (1.0, 0.94, 0.76), r=0.25)
B('isle', -1.4, 4.6, 0, 0.14, -0.1, 1.05, M['isle'], 'ground')
# 높은 간판 기둥과 둥근 간판
CY('spole', -1.6, 0, -1.6, 0.07, 6.2, M['pole'], 'props', seg=10); B('sarm', -1.6, -0.3, 6.0, 6.08, -1.64, -1.56, M['pole'], 'props')
sg = cyl('sdisk', -0.3, 1.6, -0.04, 0.04, 0.75, SIGN, 'props', seg=32); sg.rotation_euler = (math.radians(90), 0, 0); sg.location.z = 5.2
B('sred', -0.7, 0.1, 5.05, 5.35, -1.55, -1.5, M['red'], 'props')
# 어둠이 고이는 숲
for i in range(46):
    side = i % 2; x = (-24 - R.random() * 30) if side else (-14 + R.random() * 60); z = (-60 + R.random() * 100) if side else (-16 - R.random() * 40)
    if -4 < x < 15 and z > -10: continue
    TREE(f'tr{i}', x, z, 3 + R.random() * 3, 7 + R.random() * 5, M[('t1', 't2', 't3')[i % 3]])
B('wood1', -60, 60, 0, 9, -70, -52, M['t3'], 'far'); B('wood2', -70, -40, 0, 9, -70, 60, M['t3'], 'far')

# 주유기 곁의 주인: 흰 셔츠에 짙은 바지
f = human('keeper', (4.5, -1.25), math.radians(-109), 'bend', fm(M['shirt'], SKIN, M['hairG'], legs=M['pants']), dict(age=0.7, weight=0.5), floor=0.14, cloth_push=0.016, collar=True); collar('keeper', f)

point('station', 9.0, -0.4, 2.6, 240, (1.0, 0.92, 0.70), r=0.3)
world((0.085, 0.115, 0.13), 1.0)
finish_scene('gas', (-4, -10, 1.7), (2, 0, 1.7), 52, close=((2.4, -4.0, 1.5), (4.5, -1.25, 1.3), 40))
