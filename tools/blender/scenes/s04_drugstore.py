# 드러그 스토어 (Drug Store, 1927) — 밤거리 모퉁이, 홀로 환한 약국 진열창
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(road='#1c2423', walk='#5c6a60', fac='#1d2c27', stone='#3a423b', win='#0b100f', base='#2c5a44', frame='#1f4434', back='#f3eab4', dfloor='#e8dca0', dceil='#f6f0c8',
         red='#b83a2a', white='#e9e5d6', blue='#3a5a9a', jarR='#c83a2a', jarB='#3a62a8', jarY='#d8a030', boxc='#e8e0c0', sign='#efe6ae', ink='#26352f',
         ent='#cfc68a', entF='#7a8a70', door='#5a3a24', doorG='#f3eab4', entC='#d8cf96', iron='#1b3229', brick='#3b1f1a', green2='#16221f')
M = M_(C, dict(road='plaster', walk='plaster', fac='green', stone='plaster', base='green', frame='green', back='plaster', ent='plaster', brick='brick', green2='green', sign='plaster'))
WARM = mat('warmwin', '#b9a05a', vary=0.1, emit=0.8)
Y0 = 0.14
B('road', -60, 60, -0.3, 0, -50, 40, M['road'], 'ground'); B('walk', -30, 9.6, 0, Y0, -14, 2.6, M['walk'], 'ground'); B('walk2', 7, 9.6, 0, Y0, -40, -14, M['walk'], 'ground')
# 어두운 위층
B('upper', -9, 7, 4.1, 13, -13, -2, M['fac'], 'shell'); B('corn', -9.3, 7.3, 12.5, 13, -13.3, -1.7, M['stone'], 'shell')
wins('wa', 'x', -2.0, -8.5, 6.5, 5.4, 5, 1.2, 2, M['win'], M['stone'], 'shell'); wins('wb', 'x', -2.0, -8.5, 6.5, 8.9, 5, 1.2, 2, M['win'], M['stone'], 'shell')
wins('wc', 'z', 7.0, -12.5, -2.5, 5.4, 4, 1.2, 2, M['win'], M['stone'], 'shell', lit=lambda i: WARM if i == 1 else None)
B('lowerR', 3, 7, Y0, 4.1, -13, -4.4, M['fac'], 'shell'); B('lowerB', -9, 3, Y0, 4.1, -13, -3.5, M['fac'], 'shell')
# 불 켜진 진열창
B('base', -9, 3, Y0, 0.8, -2.2, -2, M['base'], 'shell'); B('fL', -9, -8.6, Y0, 4.1, -2.2, -2, M['frame'], 'shell'); B('fR', 2.6, 3, Y0, 4.1, -2.2, -2, M['frame'], 'shell'); B('fT', -9, 3, 3.0, 3.1, -2.2, -2, M['frame'], 'shell')
B('dback', -8.6, 2.6, 0.8, 3.0, -3.5, -3.4, M['back'], 'interior'); B('dfloor', -8.6, 2.6, 0.8, 0.86, -3.4, -2.2, M['dfloor'], 'interior'); B('dceil', -8.6, 2.6, 2.96, 3.0, -3.4, -2.2, M['dceil'], 'interior')
B('dL', -8.66, -8.6, 0.8, 3.0, -3.4, -2.2, M['back'], 'interior'); B('dR', 2.6, 2.66, 0.8, 3.0, -3.4, -2.2, M['back'], 'interior')
for i in range(7): B(f'drape{i}', -8.4 + i * 1.6, -7.2 + i * 1.6, 2.2, 2.96, -2.5, -2.46, M[('red', 'white', 'blue')[i % 3]], 'props')
for i, (x, c, rr) in enumerate([(-6.8, 'jarR', 0.3), (-5.2, 'jarB', 0.3), (-2.2, 'jarR', 0.26), (0.4, 'jarB', 0.34), (1.6, 'jarY', 0.2)]):
    BL(f'jar{i}', x, 1.25, -2.8, rr, M[c], 'props', 1, 1.15, 1); CY(f'jarN{i}', x, 1.5, -2.8, 0.07, 0.3, M[c], 'props', seg=12)
for i, x in enumerate((-7.8, -4, -3.2, -0.8)): B(f'bx{i}', x, x + 0.5, 0.86, 1.3 + (0.2 if i % 2 else 0), -3.2, -2.9, M['boxc'], 'props')
# 글자가 적힌 밝은 간판 띠
B('sign', -9, 3, 3.1, 4.1, -2.06, -2, M['sign'], 'shell')
text3d('signT', 'SILBERS PHARMACY', (-8.3, 1.99, 3.42), 10.6, 0.5, M['ink'], 'shell')
text3d('signT2', 'PRESCRIPTIONS   DRUGS', (-7.6, 1.99, 0.36), 8.6, 0.24, M['sign'], 'shell')
# 모퉁이의 들어간 출입구와 가는 쇠기둥
B('entW', 3, 7, Y0, 4.1, -4.4, -4.3, M['ent'], 'interior'); B('entF', 3, 7, Y0, Y0 + 0.02, -4.3, -2, M['entF'], 'interior'); B('door', 4.2, 5.8, Y0, 2.6, -4.3, -4.22, M['door'], 'interior'); B('doorG', 4.5, 5.5, 1.0, 2.3, -4.22, -4.18, M['doorG'], 'interior')
B('entL', 3, 3.06, Y0, 4.1, -4.3, -2.2, M['ent'], 'interior'); B('entC', 3, 7, 4.04, 4.1, -4.3, -2, M['entC'], 'interior'); CY('iron', 6.8, Y0, -2.2, 0.07, 3.96, M['iron'], 'shell', seg=12)
# 이웃 건물
B('nbL', -40, -11, 0, 11, -14, -2, M['brick'], 'far'); B('nbR', 16, 44, 0, 14, -30, -4, M['green2'], 'far')
wins('nl', 'x', -2.0, -39, -12, 5.0, 6, 1.2, 2, M['win'], M['stone']); wins('nr', 'x', -4.0, 17, 43, 5.4, 6, 1.2, 2, M['win'], M['stone'], lit=lambda i: WARM if i == 4 else None)
wins('nr2', 'z', 15.94, -29, -5, 5.4, 6, 1.2, 2, M['win'], M['stone'])

area('disp', -3.0, 2.8, 2.9, 10.5, 0.9, 520, (1.0, 0.94, 0.70)); area('disp2', -3.0, 2.3, 2.9, 10.5, 0.2, 160, (1.0, 0.94, 0.70), rot=(60, 0, 0))
point('ent', 5.0, 3.2, 3.6, 70, (1.0, 0.94, 0.70), r=0.2)
area('street', 8.6, -1.4, 5.0, 3, 3, 380, (0.72, 0.84, 0.80))
world((0.014, 0.022, 0.028))
finish_scene('drugstore', (4, -9, 1.6), (-2.5, 2.5, 2.0), 52)
