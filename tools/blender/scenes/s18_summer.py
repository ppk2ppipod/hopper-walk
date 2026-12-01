# 여름 저녁 (Summer Evening, 1947) — 여름밤의 현관. 천장의 등 하나가 흰 판벽과 젊은 두 사람을 차갑게 비춘다.
# 분홍 윗옷과 치마의 젊은 여인은 난간에 기대 서서 고개를 숙였고, 젊은 남자는 벽에 기대어 그녀에게 말을 건다. 밖은 검은 여름밤.
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *
R = random.Random(18)

C = dict(land='#1c2a1e', deck='#8a8a7c', deckT='#a8a898', wall='#e9e8d8', line='#d4d3c2', ceil='#f2f0d8', eave='#2a2c28', roof='#3a3c38', post='#f0efdf', rail='#e6e5d4', doorF='#5a5a50',
         cur='#f2ecc0', curL='#d8d2a8', win='#f0efdf', shade='#e0c860', dark='#3a3428', tree='#101c14', grass='#24382a', pink='#e8a0a0', skirt='#d88a8a', hairR='#b8703a', khaki='#c4bda6', pants='#3a4a6a', hairM='#5a4028')
M = M_(C, dict(land='green', deck='wood', deckT='wood', wall='plaster', ceil='plaster', post='plaster', rail='wood', tree='green'))
LAMP = mat('lamp', '#ffffff', vary=0.0, emit=8.0)
Y0 = 0.45
B('land', -80, 80, -0.3, 0, -60, 60, M['land'], 'ground')
B('deck', -7, 6, 0, Y0, -3, 0.4, M['deck'], 'shell'); B('deckT', -7, 6, Y0, Y0 + 0.02, -3, 0.4, M['deckT'], 'shell')
B('wall', -7, 6, Y0, 3.5, -3.2, -3, M['wall'], 'shell')
y = Y0 + 0.2; i = 0
while y < 3.5: B(f'ln{i}', -7, 6, y, y + 0.02, -3, -2.98, M['line'], 'shell'); y += 0.22; i += 1
B('ceil', -7.2, 6.2, 3.5, 3.62, -3, 0.6, M['ceil'], 'shell'); B('eave', -7.4, 6.4, 3.62, 3.9, -3.2, 0.8, M['eave'], 'shell'); B('roof', -8, 7, 3.9, 9, -11, -3, M['roof'], 'shell')
for i, x in enumerate((-7, -1.4, 6)): B(f'post{i}', x - 0.1, x + 0.1, Y0, 3.5, 0.2, 0.4, M['post'], 'shell')
B('rail', 5.85, 6, Y0, Y0 + 1.05, -3, 0.4, M['rail'], 'shell')
# 커튼 친 유리문과 차양을 내린 창
B('door', -4.7, -3.3, Y0, 2.9, -3, -2.95, M['doorF'], 'shell'); B('doorC', -4.45, -3.55, 1.5, 2.6, -2.95, -2.93, M['cur'], 'shell'); B('doorL', -4.0, -3.98, 1.5, 2.6, -2.93, -2.92, M['curL'], 'shell')
B('win', 0.5, 2.3, 1.2, 2.9, -3, -2.95, M['win'], 'shell'); B('winS', 0.65, 2.15, 1.35, 2.75, -2.95, -2.93, M['shade'], 'shell'); B('winD', 0.65, 2.15, 1.35, 1.7, -2.93, -2.92, M['dark'], 'shell')
BL('lamp', 2.6, 3.42, -1.2, 0.16, LAMP, 'shell', 1, 0.5, 1)
for i in range(3): B(f'step{i}', -3, -0.2, 0, Y0 - 0.15 * (i + 1), 0.4 + i * 0.3, 0.7 + i * 0.3, M['deck'], 'shell')
for i in range(14): TREE(f'tr{i}', -40 + R.random() * 80, 14 + R.random() * 28, 3 + R.random() * 2.4, 5 + R.random() * 2.5, M['tree'])

# 젊은 여인(오른쪽): 보는 사람 쪽을 향해 서서 고개를 숙이고, 왼쪽의 남자에게 얼굴만 조금 돌린다
girl = human('girl', (5.3, 0.9), math.radians(-55), 'downcast', fm(M['pink'], SKINW, M['hairR'], FACE['lipW'], legs=SKINW), dict(gender=0.0, age=0.25, weight=0.45), floor=Y0, skirt=True, sleeves='short', cloth_push=0.014, hair_push=0.02, look=-10)
long_hair('girl', girl, M['hairR'])
# 젊은 남자(왼쪽): 벽 가까이 서서 그녀 쪽(오른쪽)으로 몸을 돌려 말을 건다
boy = human('boy', (2.9, 2.5), math.radians(62), 'talk', fm(M['khaki'], SKIN, M['hairM'], legs=M['pants']), dict(age=0.25, weight=0.5), floor=Y0, cloth_push=0.016, collar=True); collar('boy', boy)

point('lampL', 2.6, 1.2, 3.25, 220, (0.95, 0.98, 1.0), r=0.12)
world((0.006, 0.010, 0.012))
finish_scene('summer', (3.2, -4.6, 1.8), (4.1, 1.6, 1.45), 44, close=((3.4, -3.0, 1.7), (4.4, 1.5, 1.4), 38))
