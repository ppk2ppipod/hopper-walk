# 호퍼의 밤 — 불이 켜진 창

에드워드 호퍼의 그림 스무 점 속을 걷는 3D 산책 앱입니다. *made by mnobst*

▶ **바로 보기: https://ppk2ppipod.github.io/hopper-walk/**

켜 두기만 하면 그림 속을 천천히 거니는 ASMR 모드로 시작하고, 15초마다 다음 그림으로 넘어갑니다.
붓자국이 보이지 않는 평평한 색면, 자로 그은 듯한 모서리, 칼로 자른 듯한 빛과 그림자로 그렸습니다.

## 그림 목록

밤을 지새우는 사람들 · 오토맷 · 밤의 창문 · 뉴욕의 영화관 · 드러그 스토어 · 뉴욕의 사무실 · 호텔 방 · 밤의 그림자 · 밤의 기차 · 주유소 · 맨해튼 브리지 루프 · 밤의 거리 · 코너 살롱 · 밤의 방 · 케이프 코드의 저녁 · 밤의 다리 · 조용한 거리 · 호텔 로비 · 야간의 창가 · 어둠 속의 집

## 조작

| 키 | 동작 |
| --- | --- |
| W A S D | 걷기 (누르면 직접 조작 시작) |
| 마우스 / 방향키 | 둘러보기 |
| Space | 점프 |
| Enter | 상호작용 |
| , / . | 이전 / 다음 그림 |
| V | 화면 표시 숨기기 |
| M | 소리 끄기 / 켜기 |

주소 끝에 `?tv` 를 붙이면 TV용 가벼운 모드로 열립니다.

## 내 컴퓨터에서 실행

```bash
python3 -m http.server 8767
```

그다음 브라우저에서 http://localhost:8767 을 엽니다.

## 새 그림 한 점을 추가하는 순서

모든 장면은 Blender에서 모델링하고 빛을 표면에 구운 뒤(GLB) 앱이 그대로 보여 줍니다. 무거운 작업(Blender·브라우저)은 한 번에 하나만 돌립니다.

1. **원작 정리** — 구도(어디서 보는가), 인물 수와 위치, 각 인물이 바라보는 방향, 옷·모자·머리 같은 특징, 간판·글씨를 먼저 적어 둡니다. 이것이 마지막 대조 기준입니다.
2. **장면 스크립트 작성** — `tools/blender/scenes/sNN_<이름>.py`. 비슷한 장면을 복사해 시작합니다.
   - `from hb import *` 로 공용 도구를 씁니다: `B()`(앱 좌표 상자), `block()`(창 달린 건물), `gable()`, `TREE()`, `text3d()`, `area()/point()/sun()` 조명, `world()` 하늘색.
   - 좌표는 앱 좌표(x, 높이, z)로 적고 +z가 보는 사람 쪽입니다(Blender의 y = -z).
   - 인물: `human(이름, (x, -z), math.radians(방향), 자세, fm(옷재질, …), dict(gender, age…), seat=앉는높이 | floor=바닥높이)`. 자세는 `tools/blender/mpfb_fig.py`의 `POSES`(sit, cup, teacup, lap, read, stand, think, arms, talk, downcast, desk, bend, counter …), `look=`로 고개를 옆으로 돌립니다. 모자: `fedora()`, `cloche()`, `cloche_low()`(눈썹까지 눌러쓴 클로슈), `cap()`.
   - 방향 0은 보는 사람(+z)을 향합니다. 원작과 방향이 맞는지 꼭 확인합니다.
   - 끝에 `finish_scene('<이름>', 카메라, 바라볼 점, 화각, close=(근접 카메라, 점, 화각))`.
3. **확인 렌더** — `/Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/scenes/sNN_<이름>.py -- preview` (원작 시점, 1~3분), `-- face` (인물 근접). 결과는 `_local/test/<이름>_preview.png`. 원작 그림과 나란히 보고 구도·인물·방향·소품을 고칩니다.
4. **굽기** — 같은 명령에 `-- bake` (10~20분). `assets/<이름>.glb` 가 생깁니다.
5. **앱에 연결**
   - `js/world.js`: 해당 `set(번호, k => { … })` 안에서 `baked(k, 'assets/<이름>.glb?v=1', { figs: [[인물이름, 방향(도), 움직임]], walkers: …, flicker: … })`. 부딪힘은 `k.col(x0, x1, z0, z1, 높이)`. GLB를 다시 구우면 `?v=` 숫자를 올려야 휴대폰이 옛 파일을 쓰지 않습니다.
   - `js/main.js`: 해당 `SC(번호, …)`에 `baked: true`, `oil`, `move`, 그리고 `tour: [[x, z, 볼x, 볼높이, 볼z, 눈높이, 화각], …]` (ASMR 모드의 숏 4개 정도).
   - `js/npc.js`에 같은 그림의 옛 인물이 있으면 지웁니다(구운 인물과 겹침).
6. **앱 확인** — `python3 -m http.server 8767` 후 브라우저에서 해당 그림으로 가서 숏마다 빈 화면·인물 위치·카메라 구도·콘솔 오류를 보고 원작과 다시 대조합니다. 소리 나는 확인 탭은 끝나면 닫습니다.
7. **커밋·푸시** — 한국어 메시지로 커밋하고 푸시하면 GitHub Pages(공개 주소)에 1~2분 뒤 반영됩니다.

## 유튜브용 긴 영상 만들기

앱에 녹화 모드(`?rec`)가 있어, 그림마다 정해진 시간(기본 90초) 동안 숏을 바꿔 가며 천천히 보여 준 화면을 프레임 단위로 뽑을 수 있습니다. 크롬과 ffmpeg만 있으면 됩니다(설치할 패키지 없음).

1. 앱 서버를 띄웁니다: `python3 -m http.server 8767`
2. 영상(1080p, 30fps): `node tools/rec/rec.mjs video _local/video/v.mp4 30 30 30 0 60` — 그림당 30초씩 20점을 차례로 세 바퀴(60장면) = 30분, 바퀴마다 다른 구도 (약 35분 걸림)
3. 소리(실시간 녹음, 동시에 돌려도 됨): `PORT=9334 node tools/rec/rec.mjs audio _local/video/a.webm 30 30 60`
4. 합치기(그림 제목 얹기, 음량 맞추기): `tools/.venv/bin/python tools/rec/mux.py _local/video/v.mp4 _local/video/a.webm _local/video/titles60.tsv _local/video/최종.mp4 30`
   - `titles.tsv`는 `번호<TAB>한국어 제목<TAB>원제 · 연도` 한 줄씩입니다.
