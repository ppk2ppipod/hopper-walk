# 뉴욕의 영화관 (New York Movie, 1939) — 어두운 객석과 흑백 화면, 벽등 아래 생각에 잠긴 안내원
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hb import *

C = dict(carpet='#4a1f1e', ceil='#2a1a18', wallD='#24181a', wallW='#8a4424', seat='#5c1f1f', seatD='#4a1818', col='#6a4c26', colT='#7e5c2e', divide='#3a2020',
         cur1='#8a2a22', cur2='#9c3228', rod='#b8843a', panel='#6e4424', step='#5a2a20', frame='#5a1c1c', gold='#6a4a22', uni='#2c4a8a', blond='#c9a45a',
         suit='#22262c', dress='#3a3040', hatD='#2a2430', brass='#6a3a22')
M = M_(C, dict(carpet='plaster', ceil='plaster', wallD='plaster', wallW='plaster', col='wood', colT='wood', panel='wood', divide='plaster', cur1='plaster', cur2='plaster'))
SCR = mat('screen', '#b9bab2', vary=0.25, scale=1.2, emit=1.5); SCR2 = mat('screen2', '#e6e6de', vary=0.1, emit=2.2); SCR3 = mat('screen3', '#6f716c', vary=0.2, emit=0.9)
GLOW = mat('glow', '#ffe9a8', vary=0.0, emit=5.0)
def B(name, x0, x1, ylo, yhi, z0, z1, m, grp, **kw): return box(name, x0, x1, -z1, -z0, ylo, yhi, m, grp, **kw)      # 앱 좌표(x, 높이, z)로 적는다

# 방
B('floor', -10, 4.4, -0.1, 0, -15, 5, M['carpet'], 'ground'); B('ceil', -10, 4.4, 7, 7.1, -15, 5, M['ceil'], 'interior')
B('back', -10, 4.4, 0, 7, -15.2, -15, M['wallD'], 'interior'); B('left', -10.2, -10, 0, 7, -15, 5, M['wallD'], 'interior')
B('right', 4.4, 4.6, 0, 7, -15, 5, M['wallW'], 'interior'); B('front', -10, 4.4, 0, 7, 5, 5.2, M['wallD'], 'interior')
# 화면: 어둠 속에서 홀로 밝은 흑백 화면
B('scr', -9.2, -2, 2.2, 6.2, -14.98, -14.9, SCR, 'interior'); B('scrA', -9.2, -5.5, 2.2, 3.8, -14.9, -14.88, SCR3, 'interior'); B('scrB', -4.6, -2.6, 3.6, 5.6, -14.9, -14.88, SCR2, 'interior')
B('frL', -9.8, -9.2, 0, 6.6, -14.9, -14.4, M['frame'], 'shell'); B('frR', -2, -1.4, 0, 6.6, -14.9, -14.4, M['frame'], 'shell'); B('frT', -9.8, -1.4, 6.2, 6.7, -14.9, -14.4, M['gold'], 'shell')
# 객석
i = 0; z = -11.4
while z <= -1.2:
    x = -9.2
    while x < -2.2:
        B(f'sb{i}', x, x + 0.66, 0, 1.05, z - 0.1, z, M['seat'], 'props', bevel=0.02); B(f'ss{i}', x, x + 0.66, 0.42, 0.5, z, z + 0.5, M['seatD'], 'props'); x += 0.78; i += 1
    z += 1.15
# 객석과 복도를 가르는 기둥과 벽
B('pillar', -1.35, -0.75, 0, 7, -4.2, -3.6, M['col'], 'shell'); B('pilB', -1.45, -0.65, 0, 0.5, -4.3, -3.5, M['colT'], 'shell'); B('pilT', -1.45, -0.65, 5.8, 7, -4.3, -3.5, M['colT'], 'shell')
B('divide', -1.4, -0.7, 0, 7, -15, -4.2, M['divide'], 'shell')
# 복도 끝: 붉은 커튼과 계단, 나무 벽
for j in range(5): B(f'cur{j}', 2.2 + j * 0.44, 2.66 + j * 0.44, 0, 4.4, -5.1, -4.9, M['cur1' if j % 2 else 'cur2'], 'interior', bevel=0.06)
B('rod', 2.1, 4.4, 4.4, 4.8, -5.2, -4.8, M['rod'], 'interior'); B('panel', -0.8, 2.1, 0, 7, -5.2, -5, M['panel'], 'interior'); B('over', 2.1, 4.4, 4.8, 7, -5.2, -5, M['panel'], 'interior')
for j in range(4): B(f'step{j}', 2.2, 4.4, j * 0.2, j * 0.2 + 0.2, -5.9 - j * 0.3, -5.6 - j * 0.3, M['step'], 'interior')
# 벽등 (세 갈래)
B('scB', 4.3, 4.4, 2.3, 2.5, -2.4, -1.4, M['brass'], 'props')
for j, z in enumerate((-2.25, -1.9, -1.55)):
    B(f'scA{j}', 4.2, 4.3, 2.5, 2.9, z - 0.02, z + 0.02, M['brass'], 'props'); ball(f'scL{j}', 4.18, -z, 3.05, 0.14, GLOW, 'props', 1, 1, 1.1)
point('sconce', 3.8, 1.9, 2.9, 110, (1.0, 0.78, 0.45), r=0.2)
area('scrL', -5.6, 14.3, 4.2, 7.0, 4.0, 260, (0.82, 0.86, 0.92), rot=(-90, 0, 0))

# 안내원: 파란 제복, 금발. 벽에 기대어 한 손을 턱에 괸다
f = human('usher', (3.85, 1.9), math.radians(-52), 'think', fm(M['uni'], SKINW, M['blond'], FACE['lipW']), dict(gender=0.0, age=0.35, weight=0.42), floor=0.0, cloth_push=0.014, hair_push=0.022, collar=True)
long_hair('usher', f, M['blond'], parts=((-0.13, 0.03, 0.09),)); collar('usher', f)
# 관객 둘 (어둠 속의 뒷모습)
a = human('aud1', (-4.97, 6.55), math.pi, 'lap', fm(M['suit']), dict(age=0.55), seat=0.5, cloth_push=0.02, collar=True); collar('aud1', a)
b = human('aud2', (-7.3, 3.1), math.pi, 'lap', fm(M['dress'], SKINW, HAIRD, FACE['lipW']), dict(gender=0.0, age=0.5), seat=0.5, sleeves='long', skirt=True, cloth_push=0.014); cloche('aud2', b, M['hatD'])

world((0.006, 0.006, 0.008))
finish_scene('nymovie', (0.6, -3.8, 1.6), (0.9, 8.0, 2.2), 52, close=((2.2, -0.6, 1.5), (3.8, 1.9, 1.45), 34))
