"""같은 도면을 학습 전 2B와 최종 2B로 검사한 결과를 나란히 놓는다. 원본 그림이 있는 폴더를 첫 번째 인자로 받는다."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
fonts = subprocess.run("fc-list | grep -iE 'NotoSansCJK-(Bold|Regular)' | cut -d: -f1", shell=True, capture_output=True, text=True).stdout.split()
BOLD, REG = next(f for f in fonts if 'Bold' in f), next(f for f in fonts if 'Regular' in f)
F = lambda p, s: ImageFont.truetype(p, s, index=1)
INK, SUB, RED, GREEN = '#1f2328', '#5b6470', '#d92b2b', '#0a8f4f'

def panels(name):
    """세 칸 그림에서 첫 칸(학습 전)과 셋째 칸(최종)을 잘라 낸다."""
    im = Image.open(os.path.join(SRC, name)).convert('RGB'); a = np.asarray(im).min(2) < 235
    rows = [y for y in range(200, im.height - 60) if a[y, 45:1530].mean() > .97]
    y0, y1 = rows[0], rows[-1]
    cols = [x for x in range(im.width) if a[y0:y1, x].mean() > .97]
    left, right = cols[0], cols[-1]
    pw = next(x for x in cols if x > left + 1300) - left
    return im.crop((left, y0, left + pw + 1, y1 + 1)), im.crop((right - pw, y0, right + 1, y1 + 1))

def make(out, title, sub, rows, stats):
    W, P, X = 3200, 1500, (80, 1620)
    ims = [[i.resize((P, round(i.height * P / i.width)), Image.LANCZOS) for i in panels(n)] for _, n in rows]
    H = 420 + sum(r[0].height + 110 for r in ims) + 40
    c = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(c)
    d.text((80, 40), title, font=F(BOLD, 68), fill=INK); d.text((80, 140), sub, font=F(REG, 40), fill=SUB)
    d.rectangle((80, 222, 130, 256), outline=GREEN, width=7); d.text((146, 238), '실제 결함', font=F(REG, 38), fill=INK, anchor='lm')
    d.rectangle((370, 222, 420, 256), outline=RED, width=5); d.text((436, 238), 'AI가 결함이라고 답한 곳', font=F(REG, 38), fill=INK, anchor='lm')
    for x, (n, s) in zip(X, stats):
        d.text((x, 325), n, font=F(BOLD, 56), fill=INK, anchor='lm'); d.text((x + P, 325), s, font=F(BOLD, 46), fill=INK, anchor='rm')
    y = 375
    for (cap, _), r in zip(rows, ims):
        d.text((80, y + 30), cap, font=F(REG, 38), fill=SUB, anchor='lm'); y += 65
        for x, i in zip(X, r): c.paste(i, (x, y)); d.rectangle((x - 2, y - 2, x + P + 1, y + i.height + 1), outline='#9aa1ab', width=3)
        y += r[0].height + 45
    c.save(os.path.join(OUT, out + '.png'))

make('15_같은_도면_검사1', '같은 도면, 다른 검사 결과', '학습에 쓰지 않은 팀 부품 LP-616_1105. 도면은 양쪽이 완전히 같고 AI의 답만 다르다',
     [('도면 전체', '같은도면1_전체_검사결과.png'), ('결함이 있는 곳 확대', '같은도면1_확대_검사결과.png')],
     [('학습 전 2B', '결함 3개 중 0개 찾음 · 오경보 48개'), ('최종 2B', '결함 3개 모두 찾음 · 오경보 0개')])
make('16_같은_도면_검사2_놓친예', '최종 AI가 결함 하나를 놓친 예', '학습에 쓰지 않은 팀 부품 LP-507_0929. 개수는 도면 한 장 전체 기준이다',
     [('도면 전체', '같은도면2_전체_검사결과.png'), ('놓친 결함(중심선이 지나가는 ø8 H7) 확대', '같은도면2_확대_검사결과.png')],
     [('학습 전 2B', '결함 2개 중 0개 찾음 · 오경보 47개'), ('최종 2B', '결함 2개 중 1개 찾음 · 오경보 0개')])
