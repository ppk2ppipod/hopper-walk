# 호텔 방 (Hotel Room, 1931) — 좁은 방, 침대 가에 앉아 종이를 내려다보는 여인
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(floor='#5c7a5c', ceil='#e8e4cc', back='#d2d2a2', left='#f0ead0', right='#dcc462', front='#bdb890', pane='#0a1014', shade='#e0c860', sill='#f2eed8', cord='#2a2420',
         sheet='#f2efe4', bedD='#3a2c22', headb='#3a241a', pillow='#f8f6ee', arm='#2f5a44', cloth='#b0483a', dresser='#4a2c1c', dresT='#5a3622', hat='#1c1a18',
         bag='#7a5630', bag2='#5a4028', shoe='#1c1a18', slip='#e08f82', hairK='#3a2a20', paper='#e9e4cf')
M = M_(C, dict(floor='green', ceil='plaster', back='plaster', left='plaster', right='plaster', front='plaster', dresser='wood', dresT='wood', headb='wood', bag='wood', arm='green'))

B('floor', -2.6, 2.6, -0.1, 0, -4, 3.4, M['floor'], 'ground'); B('ceil', -2.6, 2.6, 3.4, 3.5, -4, 3.4, M['ceil'], 'interior')
B('back', -2.6, 2.6, 0, 3.4, -4.2, -4, M['back'], 'interior'); B('left', -2.8, -2.6, 0, 3.4, -4, 3.4, M['left'], 'interior'); B('right', 2.6, 2.8, 0, 3.4, -4, 3.4, M['right'], 'interior'); B('front', -2.6, 2.6, 0, 3.4, 3.4, 3.6, M['front'], 'interior')
# 뒷벽의 창: 노란 차양, 바깥은 밤
B('pane', 0.4, 1.9, 1.0, 2.9, -4.0, -3.96, M['pane'], 'interior'); B('shade', 0.4, 1.9, 2.0, 2.9, -3.96, -3.93, M['shade'], 'interior'); B('sill', 0.28, 2.02, 0.88, 1.0, -4.0, -3.86, M['sill'], 'interior'); B('cord', 1.13, 1.17, 1.6, 2.0, -3.93, -3.9, M['cord'], 'props')
B('wjL', 0.3, 0.4, 1.0, 3.0, -4.0, -3.92, M['sill'], 'interior'); B('wjR', 1.9, 2.0, 1.0, 3.0, -4.0, -3.92, M['sill'], 'interior'); B('wjT', 0.3, 2.0, 2.9, 3.0, -4.0, -3.92, M['sill'], 'interior')
# 침대: 흰 시트의 큰 덩어리, 짙은 머리판
B('sheet', -2.5, -0.3, 0.3, 0.62, -3.5, 0.6, M['sheet'], 'props', bevel=0.05); B('bedD', -2.5, -0.3, 0, 0.3, -3.5, 0.6, M['bedD'], 'props')
B('headb', -2.56, -0.24, 0, 1.25, -3.7, -3.5, M['headb'], 'props'); B('footb', -2.56, -0.24, 0, 0.8, 0.6, 0.7, M['headb'], 'props'); B('pillow', -2.3, -1.3, 0.62, 0.78, -3.4, -2.8, M['pillow'], 'props', bevel=0.06)
# 초록 안락의자와 걸쳐 둔 옷, 서랍장과 모자, 바닥의 가방과 구두
B('armS', 1.4, 2.2, 0.0, 0.44, 0.7, 1.5, M['arm'], 'props', bevel=0.04); B('armB', 2.0, 2.3, 0.44, 1.05, 0.7, 1.5, M['arm'], 'props', bevel=0.04)
B('armL', 1.4, 2.2, 0.44, 0.66, 0.6, 0.76, M['arm'], 'props', bevel=0.03); B('armR', 1.4, 2.2, 0.44, 0.66, 1.44, 1.6, M['arm'], 'props', bevel=0.03); B('clothes', 1.5, 2.0, 0.44, 0.52, 0.9, 1.3, M['cloth'], 'props', bevel=0.02)
B('dresser', 1.7, 2.5, 0, 1.15, -3.2, -1.8, M['dresser'], 'props'); B('dresT', 1.65, 2.55, 1.15, 1.2, -3.25, -1.75, M['dresT'], 'props')
CY('hatB', 2.1, 1.2, -2.5, 0.2, 0.012, M['hat'], 'props'); CY('hatC', 2.1, 1.21, -2.5, 0.1, 0.11, M['hat'], 'props')
B('bag', 0.1, 0.9, 0, 0.5, 0.5, 0.75, M['bag'], 'props', bevel=0.02); B('bag2', 0.2, 0.75, 0, 0.36, 1.0, 1.3, M['bag2'], 'props', bevel=0.02)
B('sh1', -0.1, 0.02, 0, 0.1, -0.5, -0.24, M['shoe'], 'props', bevel=0.02); B('sh2', 0.08, 0.2, 0, 0.1, -0.44, -0.18, M['shoe'], 'props', bevel=0.02)

# 침대 가에 앉아 종이를 읽는 여인
w = human('woman', (-0.5, 1.3), math.radians(90), 'read', fm(M['slip'], SKINW, M['hairK'], FACE['lipW']), dict(gender=0.0, age=0.36, weight=0.5), seat=0.64, sleeves='short', cloth_push=0.012, hair_push=0.022)
pp = [box('paper', -0.11, 0.11, -0.005, 0.005, -0.08, 0.08, M['paper'], 'fig')]
c = (w['neck'] + w['front'] * 0.34); pp[0].location = (c.x, c.y, 0.98); pp[0].rotation_euler = (math.radians(35), 0, math.radians(90)); mpfb_fig.attach(w, pp, 'spine03')

point('ceil', -0.2, 0.8, 3.0, 150, (1.0, 0.96, 0.82), r=0.25)
world((0.010, 0.014, 0.020))
finish_scene('hotelroom', (0.9, -2.8, 1.6), (-0.7, 1.4, 1.0), 52, close=((1.4, -0.4, 1.3), (-0.5, 1.3, 1.0), 40))
