# 일요일 이른 아침 (Early Sunday Morning, 1930) — 텅 빈 거리를 따라 길게 이어진 붉은 벽돌 2층 건물. 아래층은 문 닫은 가게들,
# 위층 창은 저마다 다른 높이로 차양을 내렸다. 보도의 이발소 기둥과 소화전이 오른쪽 낮은 아침 해에 긴 그림자를 드리운다. 사람은 없다.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(road='#7c8488', walk='#d6cfa4', brick='#b04a30', corn='#4a4640', cornD='#5a544a', dent='#3a3630', band='#3a4a42', win='#1a2426', trim='#d8d0b0',
         shY='#d8b84a', shW='#ece8dc', shG='#e8e4d4', f1='#3a5a40', f2='#2e4a36', f3='#7a3a2a', f4='#3a5a40', f5='#4a6a48', door='#1a1e1e', awnY='#c8a850', awnB='#c8a850',
         pole='#f0ece0', red='#b8322a', blue='#3a5a9a', base='#3a3a38', hyd='#3f5a4a', tall='#2a2e30')
M = M_(C, dict(road='plaster', walk='plaster', brick='brick', corn='plaster', f1='wood', f2='wood', f3='wood', f4='wood', f5='wood', tall='plaster'))
B('road', -160, 160, -0.3, 0, -100, 120, M['road'], 'ground'); B('walk', -120, 120, 0, 0.16, -3, 3.6, M['walk'], 'ground')
# 길게 이어진 붉은 벽돌 2층 건물과 처마
B('bldg', -60, 60, 0, 8.6, -14, -3, M['brick'], 'shell'); B('corn', -60.3, 60.3, 8.0, 8.6, -14.3, -2.6, M['corn'], 'shell'); B('cornD', -60.2, 60.2, 7.5, 8.0, -14.2, -2.8, M['cornD'], 'shell')
x = -60.0; i = 0
while x < 60: B(f'dent{i}', x, x + 0.3, 7.0, 7.5, -3, -2.75, M['dent'], 'shell'); x += 1.9; i += 1
B('band', -60, 60, 3.9, 4.25, -3, -2.9, M['band'], 'shell')
# 2층의 창: 저마다 다른 높이로 내린 노랑·흰·초록 차양
SH = [('shY', 0.55), ('shW', 0.35), None, ('shY', 0.3), ('shW', 0.7), ('shG', 0.5)]
def shade(i, fl):
    s = SH[(i * 7 + 3) % 6]; return (M[s[0]], s[1]) if s else None
step = 118 / 30
for i in range(30):
    c = -59 + step * (i + 0.5)
    B(f'w{i}', c - 0.62, c + 0.62, 4.9, 6.9, -3, -2.94, M['win'], 'shell'); B(f'ws{i}', c - 0.74, c + 0.74, 4.76, 4.9, -3, -2.88, M['trim'], 'shell'); B(f'wh{i}', c - 0.7, c + 0.7, 6.9, 7.02, -3, -2.91, M['trim'], 'shell')
    s = shade(i, 0)
    if s: B(f'wd{i}', c - 0.62, c + 0.62, 6.9 - 2.0 * s[1], 6.9, -2.94, -2.92, s[0], 'shell')
# 1층의 가게들: 짙은 초록·검정·붉은 나무 틀, 어두운 진열창, 몇 곳은 차양
FR = ['f1', 'f2', 'f3', 'f4', 'f5']
x = -60.0; i = 0
while x < 60:
    m = M[FR[i % 5]]
    B(f'sf{i}', x + 0.15, x + 7.85, 0.16, 3.9, -3, -2.9, m, 'shell'); B(f'sw{i}', x + 0.6, x + 4.6, 1.0, 3.2, -2.9, -2.86, M['win'], 'shell'); B(f'sd{i}', x + 5.2, x + 6.6, 0.16, 3.0, -2.9, -2.86, M['door'], 'shell')
    B(f'sdw{i}', x + 5.4, x + 6.4, 1.2, 2.7, -2.86, -2.84, M['win'], 'shell'); B(f'st{i}', x + 5.2, x + 6.6, 3.1, 3.6, -2.9, -2.86, M['win'], 'shell'); B(f'sm{i}', x + 2.55, x + 2.65, 1.0, 3.2, -2.86, -2.82, m, 'shell')
    if i % 3 == 1: Q(f'awn{i}', [(x + 0.4, 3.7, -2.9), (x + 4.8, 3.7, -2.9), (x + 4.8, 2.8, -1.7), (x + 0.4, 2.8, -1.7)], M['awnY' if i % 2 else 'awnB'], 'shell', 0.04)
    x += 8; i += 1
# 이발소 기둥과 소화전
CY('pB', 4, 0.16, 1.0, 0.2, 0.14, M['base'], 'props', seg=16); CY('pole', 4, 0.16, 1.0, 0.16, 1.5, M['pole'], 'props', seg=20)
for k in range(4): CY(f'pS{k}', 4, 0.3 + k * 0.36, 1.0, 0.165, 0.16, M['red' if k % 2 else 'blue'], 'props', seg=20)
BL('pT', 4, 1.74, 1.0, 0.17, M['pole'], 'props')
CY('hyd', -3.5, 0.16, 1.6, 0.14, 0.5, M['hyd'], 'props', seg=14); BL('hydT', -3.5, 0.68, 1.6, 0.15, M['hyd'], 'props'); B('hydA', -3.74, -3.26, 0.42, 0.52, 1.54, 1.66, M['hyd'], 'props')
# 오른쪽 위로 솟은 어두운 높은 건물
B('tall', 15, 40, 0, 26, -44, -16, M['tall'], 'far')

sun('sun', (-0.9, 0.42, -0.17), 4.2, (1.0, 0.93, 0.80), angle=1.2)
world((0.50, 0.62, 0.72), 0.9)
finish_scene('sunday', (1.5, -11, 2.2), (1.5, 3, 4.4), 46, sizes=dict(shell=4096), close=((-3, -5, 1.4), (-6, -1.2, 1.0), 40))
