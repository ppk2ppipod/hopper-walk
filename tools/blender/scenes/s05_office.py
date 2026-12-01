# 뉴욕의 사무실 (Office at Night, 1940) — 천장 가까이에서 내려다본 좁은 사무실. 서류함 앞의 여인과 책상의 남자
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(carpet='#3c6447', ceil='#cfcbb2', wall='#d6d2b8', wallL='#c8c4aa', wallR='#cdc9ae', wallF='#b8b49c', skirt='#3a2c22', shade='#e2d8a6', frame='#7a6a44', cord='#2a2620',
         cab='#2f4a3a', cabD='#22382c', brassH='#b8a058', paper='#f0ecdc', desk='#5e3620', deskT='#74462a', deskD='#3a2216', phone='#1c1a18', stand='#3a2c20', lampG='#3a7a52',
         desk2='#583420', desk2T='#6a4028', typew='#161616', chairA='#3a2418', chairB='#4a2c1c', door='#6a4426', doorG='#c4ccc0', umb='#1c1c20',
         blue='#2c4a9a', hairK='#2a1c18', suit='#3a3c40')
M = M_(C, dict(carpet='green', ceil='plaster', wall='plaster', wallL='plaster', wallR='plaster', wallF='plaster', desk='wood', deskT='wood', desk2='wood', desk2T='wood', door='wood', cab='green'))
GLOW = mat('glow', '#f4f0b8', vary=0.0, emit=4.0)

# 방 (오른쪽 벽에는 창을 실제로 뚫어 가로등 빛이 들게 한다)
B('floor', -4.4, 4.4, -0.1, 0, -4, 4.6, M['carpet'], 'ground'); B('ceil', -4.4, 4.4, 4.4, 4.5, -4, 4.6, M['ceil'], 'interior')
B('back', -4.4, 4.4, 0, 4.4, -4.2, -4, M['wall'], 'interior'); B('left', -4.6, -4.4, 0, 4.4, -4, 4.6, M['wallL'], 'interior'); B('front', -4.4, 4.4, 0, 4.4, 4.6, 4.8, M['wallF'], 'interior')
B('rA', 4.4, 4.6, 0, 0.95, -4, 4.6, M['wallR'], 'interior'); B('rB', 4.4, 4.6, 3.1, 4.4, -4, 4.6, M['wallR'], 'interior'); B('rC', 4.4, 4.6, 0.95, 3.1, -4, -2.4, M['wallR'], 'interior'); B('rD', 4.4, 4.6, 0.95, 3.1, -0.3, 4.6, M['wallR'], 'interior')
B('sk1', -4.4, 4.4, 0, 0.16, -4, -3.95, M['skirt'], 'interior'); B('sk2', -4.4, -4.35, 0, 0.16, -4, 4.6, M['skirt'], 'interior'); B('sk3', 4.35, 4.4, 0, 0.16, -4, 4.6, M['skirt'], 'interior')
# 창: 반쯤 올린 차양과 끈
B('shade', 4.42, 4.46, 2.3, 3.1, -2.4, -0.3, M['shade'], 'interior'); B('wsill', 4.24, 4.5, 0.82, 0.95, -2.5, -0.2, M['frame'], 'interior')
B('wj1', 4.3, 4.5, 0.95, 3.2, -2.5, -2.4, M['frame'], 'interior'); B('wj2', 4.3, 4.5, 0.95, 3.2, -0.3, -0.2, M['frame'], 'interior'); B('wj3', 4.3, 4.5, 3.1, 3.2, -2.5, -0.2, M['frame'], 'interior')
B('cord', 4.3, 4.32, 1.55, 2.3, -1.37, -1.35, M['cord'], 'props'); BL('cordB', 4.31, 1.5, -1.36, 0.045, M['cord'], 'props')
# 뒷벽 왼쪽의 짙은 초록 서류함: 서랍 하나가 열려 있다
B('cab', -2.5, -1.45, 0, 1.78, -3.95, -3.2, M['cab'], 'props', bevel=0.01)
for i, y in enumerate((0.45, 0.89, 1.33)): B(f'cabL{i}', -2.46, -1.49, y - 0.02, y, -3.2, -3.18, M['cabD'], 'props')
for i, y in enumerate((0.22, 0.66, 1.56)): B(f'cabH{i}', -2.08, -1.86, y, y + 0.05, -3.2, -3.16, M['brassH'], 'props')
B('drawer', -2.46, -1.49, 0.91, 1.31, -3.2, -2.72, M['cab'], 'props'); B('files', -2.4, -1.55, 1.2, 1.3, -3.15, -2.78, M['paper'], 'props')
# 가운데의 큰 책상: 초록 갓의 등, 서류, 전화기
B('desk', 0.3, 3.2, 0, 0.8, -2.35, -1.05, M['desk'], 'props'); B('deskT', 0.2, 3.3, 0.8, 0.87, -2.45, -0.95, M['deskT'], 'props', bevel=0.01); B('deskF', 0.36, 3.14, 0.1, 0.72, -1.05, -1.02, M['deskD'], 'props')
B('pap1', 1.0, 1.75, 0.87, 0.89, -1.9, -1.35, M['paper'], 'props'); B('pap2', 2.0, 2.45, 0.87, 0.89, -1.5, -1.15, M['paper'], 'props'); B('phone', 0.5, 0.85, 0.87, 0.99, -2.2, -1.9, M['phone'], 'props', bevel=0.02)
CY('dlS', 2.75, 0.87, -1.35, 0.025, 0.36, M['stand'], 'props', seg=10); BL('dlG', 2.75, 1.3, -1.35, 0.2, M['lampG'], 'props', 1.3, 0.55, 0.9); BL('dlL', 2.75, 1.22, -1.35, 0.1, GLOW, 'props', 1.2, 0.3, 0.8)
chair('chA', 1.75, -3.0, -14, M['chairA'])
# 앞쪽 왼편의 타자기 책상과 의자
B('d2', -2.6, -1.2, 0, 0.72, 0.5, 1.35, M['desk2'], 'props'); B('d2T', -2.66, -1.14, 0.72, 0.77, 0.44, 1.41, M['desk2T'], 'props'); B('typew', -2.15, -1.6, 0.77, 0.98, 0.7, 1.15, M['typew'], 'props', bevel=0.02); B('typeP', -2.08, -1.67, 0.98, 1.2, 0.76, 0.78, M['paper'], 'props')
chair('chB', -1.85, 2.0, 190, M['chairB'])
# 왼쪽 벽의 문, 기대어 둔 우산, 양탄자에 떨어진 종이
B('door', -4.4, -4.32, 0, 2.7, 0.2, 1.4, M['door'], 'interior'); B('doorG', -4.34, -4.29, 1.2, 2.4, 0.4, 1.2, M['doorG'], 'interior'); B('knob', -4.3, -4.26, 1.0, 1.08, 1.22, 1.3, M['stand'], 'props')
u = cyl('umb', -4.22, 1.35, 0, 1.08, 0.035, M['umb'], 'props', seg=10, r2=0.012); u.rotation_euler = (math.radians(-14), math.radians(-6), 0)
p = box('floorpap', -0.6, -0.1, 0.0, 0.42, 0.004, 0.012, M['paper'], 'props'); p.rotation_euler = (0, 0, math.radians(24))

# 서류함 앞의 푸른 옷 여인 (책상 쪽을 돌아본다), 책상의 남자
w = human('woman', (-0.95, 2.95), math.radians(100), 'stand', fm(M['blue'], SKINW, M['hairK'], FACE['lipW']), dict(gender=0.0, age=0.38, weight=0.5, cupsize=0.6), floor=0.0, sleeves='short', cloth_push=0.014, hair_push=0.02)
bun('woman', w, M['hairK'])
m = human('boss', (1.75, 2.82), math.radians(-10), 'desk', fm(M['suit']), dict(age=0.6, weight=0.55), seat=0.47, cloth_push=0.02, collar=True); collar('boss', m)

point('ceil', 0.6, 0.9, 4.0, 230, (1.0, 0.94, 0.78), r=0.25); point('desklamp', 2.75, 1.25, 1.18, 6, (0.92, 1.0, 0.72), r=0.05)
sun('street', (-5.0, 4.2, -0.8), 4.0, (0.92, 0.96, 0.90), angle=1.5)
world((0.010, 0.014, 0.020))
finish_scene('office', (-2.9, -3.9, 3.5), (0.7, 1.9, 0.7), 54, close=((0.2, 0.2, 1.7), (0.6, 2.9, 1.2), 44))
