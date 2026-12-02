# 철길의 노을 (Railroad Sunset, 1929) — 붉은 노을을 등진 신호소의 검은 실루엣과 반짝이는 두 줄의 레일
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(land='#1f2e22', bank='#3a3a34', bed='#45443c', tie='#2a221c', rail='#5a5a5a', dark='#141a18', roof='#1c2422', winG='#3a4a3c', door='#2a342c', hill1='#2a5a30', hill2='#1e3a26', hill3='#16261f', cloud='#3a2c3a')
M = M_(C, dict(land='green', bank='plaster', bed='plaster', dark='green', roof='green'))
GLINT = mat('glint', '#e8a058', vary=0.0, emit=1.6); WIN = mat('winlit', '#6a7a56', vary=0.1, emit=0.7)
B('land', -260, 260, -0.3, 0, -200, 120, M['land'], 'ground')
# 가로지르는 철길: 자갈 둑, 침목, 노을빛을 받아 반짝이는 레일
poly('bankF', [(-200, -2.6), (200, -2.6), (200, -1.6), (-200, -1.6)], 0, 0.02, M['bank'], 'ground')
b1 = B('bankS1', -200, 200, 0.0, 0.5, 1.6, 2.6, M['bank'], 'ground'); b2 = B('bankS2', -200, 200, 0.0, 0.5, -2.4, -1.4, M['bank'], 'ground')
B('bed', -200, 200, 0, 0.5, -1.4, 1.6, M['bed'], 'ground')
x = -60.0; i = 0
while x < 60: B(f'tie{i}', x, x + 0.28, 0.5, 0.56, -0.9, 1.1, M['tie'], 'props'); x += 0.7; i += 1
for i, z in enumerate((-0.55, 0.75)): B(f'rail{i}', -200, 200, 0.56, 0.68, z - 0.04, z + 0.04, M['rail'], 'props'); B(f'railG{i}', -200, 200, 0.68, 0.69, z - 0.03, z + 0.03, GLINT, 'props')
# 신호소
B('tower', -11.5, -7.5, 0, 6.2, -6.5, -3.5, M['dark'], 'shell'); B('eave', -12, -7, 6.2, 6.45, -7, -3, M['dark'], 'shell')
bm = bmesh.new()                                  # 우진각 지붕
v = [bm.verts.new(p) for p in [(-12.2, 2.8, 6.45), (-6.8, 2.8, 6.45), (-6.8, 7.2, 6.45), (-12.2, 7.2, 6.45), (-10.4, 4.5, 8.2), (-8.6, 4.5, 8.2), (-8.6, 5.5, 8.2), (-10.4, 5.5, 8.2)]]
for f in [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]: bm.faces.new([v[j] for j in f])
me = bpy.data.meshes.new('roof'); bm.to_mesh(me); bm.free(); ro = bpy.data.objects.new('roof', me); col.objects.link(ro); finish(ro, M['roof'], 'shell')
B('chim', -9.9, -9.4, 8.2, 9.6, -5.3, -4.8, M['dark'], 'shell')
for i, x in enumerate((-10.9, -9.5, -8.1)): B(f'tw{i}', x - 0.5, x + 0.5, 4.0, 5.9, -3.5, -3.44, WIN, 'shell')
for i, z in enumerate((-5.9, -4.1)): B(f'tws{i}', -7.56, -7.5, 4.0, 5.9, z - 0.5, z + 0.5, WIN, 'shell')
B('tdoor', -10, -9, 0.2, 2.2, -3.5, -3.46, M['door'], 'shell')
for i in range(5): B(f'st{i}', -7.5, -6.2, i * 0.5, i * 0.5 + 0.1, -4.2, -3.6, M['dark'], 'shell')
CY('sig', -4.6, 0, -3.6, 0.08, 7.4, M['dark'], 'props', seg=10); B('sigA', -4.6, -3.7, 6.6, 6.72, -3.66, -3.54, M['dark'], 'props'); B('sigB', -4.6, -3.9, 5.9, 6.0, -3.66, -3.54, M['dark'], 'props'); CY('pole2', 9, 0, -4.4, 0.07, 5.6, M['dark'], 'props', seg=10)
B('tankB', -13.6, -12.4, 0, 1.3, -5.2, -4.2, M['dark'], 'props'); CY('tank', -13, 1.3, -4.7, 0.5, 0.9, M['dark'], 'props', seg=16)
# 낮게 굽이치는 검푸른 언덕
for i, (x, z, sx, sy, c) in enumerate([(-90, -90, 150, 9, 'hill1'), (70, -110, 170, 12, 'hill2'), (10, -150, 240, 16, 'hill3'), (-160, -130, 120, 14, 'hill2'), (170, -80, 90, 8, 'hill1')]):
    BL(f'hill{i}', x, 0, z, 1.0, M[c], 'far', sx, sy, 30)

# 지평선 위로 가늘게 가로 누운 짙은 구름 띠
for i, (x, y, z, sx) in enumerate([(-40, 14, -320, 220), (60, 20, -330, 260), (90, 26, -340, 200), (-80, 31, -340, 160), (30, 9, -300, 300)]): BL(f'cloud{i}', x, y, z, 1.0, M['cloud'], 'far', sx, 1.6, 4)
sun('sunset', (0.0, -1.0, -0.035), 2.2, (1.0, 0.45, 0.2), angle=4.0)        # 지평선 바로 위의 해: 보는 사람 쪽으로 비춘다
world((0.07, 0.085, 0.075), 1.0)
finish_scene('railroad', (3, -11, 1.7), (-6, 5, 4.5), 52)
