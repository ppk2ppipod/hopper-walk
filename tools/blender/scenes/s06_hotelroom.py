# 호텔 방 (Hotel Room, 1931) — 늦은 밤의 호텔 방. 연어빛 분홍 속옷의 여인이 침대 가장자리에 앉아 무릎 위의 작은 종이(열차 시간표)를 읽는다.
# 고개를 숙였고, 적갈색 머리를 올렸고, 맨다리로 바닥을 딛었다. 짙은 마호가니 침대(왼쪽의 둥근 발판, 오른쪽 머리판)에 희푸른 시트와 분홍 담요.
# 뒷벽은 크림색, 오른쪽에 주황 갈색 창틀과 흰 커튼, 그 앞에 초록 안락의자. 오른쪽 아래에 노란 가방, 왼쪽 벽은 짙은 푸른 회색.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(floor='#2e3e36', back='#e8e0cc', left='#4a5a66', ceil='#e0d8c4', mahog='#5a1c16', mahogL='#7a2a1e', sheet='#dfe4ea', sheetB='#9ab0c8', pink='#d8a0a0', frame='#a8582a',
         curtain='#ecebe4', winL='#f4ecd0', arm='#1f5a4a', armD='#164438', bag='#c8a040', slip='#e48a7c', hairA='#a0582a', paper='#f2eee0')
M = M_(C, dict(floor='plaster', back='plaster', left='plaster', ceil='plaster', mahog='wood', mahogL='wood', arm='green', sheet='plaster'))
WIN = mat('winGlow', '#efe6c8', vary=0.05, emit=0.55)

B('floor', -2.4, 2.8, -0.1, 0, -2.6, 3.0, M['floor'], 'ground'); B('ceil', -2.4, 2.8, 3.2, 3.3, -2.6, 3.0, M['ceil'], 'interior')
B('back', -2.4, 2.8, 0, 3.2, -2.75, -2.6, M['back'], 'interior'); B('left', -2.55, -2.4, 0, 3.2, -2.6, 3.0, M['left'], 'interior'); B('right', 2.8, 2.95, 0, 3.2, -2.6, 3.0, M['back'], 'interior')
# 오른쪽 창: 주황 갈색 창틀, 밝은 창, 흰 커튼
B('win', 1.55, 2.6, 0.9, 2.9, -2.6, -2.58, WIN, 'interior'); B('winF', 1.4, 1.58, 0.8, 3.0, -2.6, -2.5, M['frame'], 'interior'); B('winF2', 1.4, 2.7, 2.9, 3.0, -2.6, -2.5, M['frame'], 'interior')
B('curt', 2.35, 2.75, 0.4, 3.0, -2.55, -2.4, M['curtain'], 'interior', bevel=0.05)
# 침대: 짙은 마호가니 틀, 왼쪽은 둥근 발판, 오른쪽은 머리판
BX0, BX1, BZ0, BZ1 = -1.7, 1.5, -2.25, -0.95
B('bedBase', BX0, BX1, 0.15, 0.42, BZ0, BZ1, M['mahog'], 'props'); B('mattress', BX0 + 0.08, BX1 - 0.08, 0.42, 0.62, BZ0 + 0.05, BZ1 - 0.02, M['sheet'], 'props', bevel=0.06)
B('sheetEdge', BX0 + 0.08, BX1 - 0.08, 0.3, 0.6, BZ1 - 0.03, BZ1 + 0.01, M['sheetB'], 'props'); B('blanket', 0.5, BX1 - 0.1, 0.62, 0.7, BZ0 + 0.1, BZ1 + 0.0, M['pink'], 'props', bevel=0.04)
B('foot', BX0 - 0.12, BX0 + 0.04, 0, 0.9, BZ0 - 0.04, BZ1 + 0.04, M['mahogL'], 'props', bevel=0.03); cy = cyl('footR', BX0 - 0.04, -(BZ0 + BZ1) / 2, 0.84, 1.0, 0.13, M['mahogL'], 'props', seg=20)
cy.rotation_euler = (math.radians(90), 0, 0); cy.scale = (1, 1, (BZ1 - BZ0 + 0.1) / 0.16)
B('head', BX1 - 0.04, BX1 + 0.1, 0, 0.98, BZ0 - 0.04, BZ1 + 0.04, M['mahog'], 'props', bevel=0.03)
B('legs', BX0, BX1, 0, 0.15, BZ0 + 0.1, BZ1 - 0.1, M['mahog'], 'props')
# 초록 안락의자 (창 앞, 등을 창 쪽에)
B('armS', 1.75, 2.65, 0.1, 0.48, -2.35, -1.45, M['arm'], 'props', bevel=0.08); B('armB', 1.75, 2.65, 0.48, 1.05, -2.35, -2.05, M['armD'], 'props', bevel=0.1)
B('armL', 1.65, 1.85, 0.1, 0.72, -2.35, -1.45, M['armD'], 'props', bevel=0.08); B('armR', 2.55, 2.75, 0.1, 0.72, -2.35, -1.45, M['armD'], 'props', bevel=0.08)
# 노란 가방
B('bag', 1.9, 2.6, 0, 0.45, -0.6, -0.3, M['bag'], 'props', bevel=0.04); B('bagH', 2.15, 2.35, 0.45, 0.52, -0.47, -0.43, M['mahog'], 'props')

# 여인: 침대 가장자리에 앉아 고개를 숙이고 무릎 위의 종이를 읽는다
FM = fm(M['slip'], SKINW, M['hairA'], FACE['lipW'], legs=SKINW); FM['shoe'] = SKINW            # 맨발
w = human('woman', (-0.15, 1.0), math.radians(32), 'lapread', FM, dict(gender=0.0, age=0.32, weight=0.5), seat=0.62, skirt=True, sleeves='short', cloth_push=0.012, hair_push=0.02)
bun('woman', w, M['hairA'])
pp = [box('paper', -0.06, 0.06, -0.003, 0.003, -0.085, 0.085, M['paper'], 'fig')]; c = w['neck'] + w['front'] * 0.42; pp[0].location = (c.x, c.y, 0.8); pp[0].rotation_euler = (math.radians(25), 0, math.radians(32)); mpfb_fig.attach(w, pp, 'spine03')

area('ceilL', -0.2, 0.4, 3.15, 2.6, 2.6, 260, (1.0, 0.95, 0.84)); area('winL', 2.05, 2.3, 1.9, 1.0, 2.0, 120, (1.0, 0.95, 0.85), rot=(-90, 0, 0))
point('fill', -1.0, -2.0, 2.0, 60, (1.0, 0.95, 0.88), r=0.4)
world((0.02, 0.02, 0.025))
finish_scene('hotelroom', (-0.75, -1.55, 1.3), (-0.05, 1.1, 0.8), 46, close=((-0.5, -1.2, 1.2), (-0.15, 1.0, 0.85), 34))
