# 녹화한 영상과 소리를 합쳐 유튜브용 최종 영상을 만든다.
#   tools/.venv/bin/python tools/rec/mux.py <영상.mp4> <소리.webm> <제목목록.tsv> <출력.mp4> [그림당 초=90]
# 그림이 바뀔 때마다 왼쪽 아래에 한국어 제목과 원제·연도를 잠시 띄우고(앱의 제목 표시와 같은 자리),
# 소리는 유튜브 기준에 가까운 음량(-18 LUFS)으로 맞추며, 처음과 끝은 천천히 밝아지고 어두워진다.
# (이 ffmpeg에는 글자 필터가 없어, 제목은 PIL로 투명 PNG를 만들어 얹는다)
import subprocess, sys, os, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
vid, aud, tsv, out = sys.argv[1:5]; SEC = float(sys.argv[5]) if len(sys.argv) > 5 else 90.0
FONT = '/System/Library/Fonts/AppleSDGothicNeo.ttc'
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vid]).decode().strip())
rows = [l.split('\t') for l in open(tsv, encoding='utf-8').read().strip().split('\n')]
rows = [r for r in rows if int(r[0]) * SEC < dur]
tmp = tempfile.mkdtemp(prefix='hopper-mux-')

def card(name, sub, path):
    W, H = 1100, 190
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(FONT, 50, index=0); f2 = ImageFont.truetype(FONT, 27, index=0)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for dd, txt, xy, f in ((ds, name, (34, 40), f1), (ds, sub, (36, 112), f2)): dd.text((xy[0] + 2, xy[1] + 2), txt, font=f, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(3)); im.alpha_composite(sh)
    d.text((34, 40), name, font=f1, fill=(244, 239, 224, 255)); d.text((36, 112), sub, font=f2, fill=(216, 208, 188, 255))
    im.save(path)

inputs = ['-i', vid, '-i', aud]; chain = []; last = '0:v'
for k, (i, name, sub) in enumerate(rows):
    p = os.path.join(tmp, f'c{i}.png'); card(name, sub, p)
    t0 = int(i) * SEC + (2.5 if int(i) else 1.5)                    # 장면이 밝아진 뒤에 나타난다
    inputs += ['-loop', '1', '-t', '9', '-i', p]
    n = k + 2
    chain.append(f"[{n}:v]format=rgba,fade=t=in:st=0:d=1.2:alpha=1,fade=t=out:st=6.6:d=1.6:alpha=1,setpts=PTS+{t0}/TB[t{k}]")
    nxt = f'v{k}'; chain.append(f"[{last}][t{k}]overlay=x=40:y=H-230:eof_action=pass[{nxt}]"); last = nxt
chain.append(f"[{last}]fade=t=in:st=0:d=2,fade=t=out:st={dur - 4:.2f}:d=4[v]")
chain.append(f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,loudnorm=I=-18:TP=-2:LRA=11,afade=t=in:st=0:d=3,afade=t=out:st={dur - 5:.2f}:d=5[a]")
cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(chain), '-map', '[v]', '-map', '[a]',
       '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{dur:.2f}', out]
subprocess.check_call(cmd)
print('완성', out)
