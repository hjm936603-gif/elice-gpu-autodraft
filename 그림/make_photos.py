"""프로젝트에서 나온 실제 화면·도면 그림을 보기 좋게 모은다. 원본 경로는 첫 번째 인자로 받는다."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
SRC = sys.argv[1]
OUT = os.path.dirname(os.path.abspath(__file__))
fonts = subprocess.run("fc-list | grep -iE 'NotoSansCJK-(Bold|Regular)' | cut -d: -f1", shell=True, capture_output=True, text=True).stdout.split()
BOLD, REG = next(f for f in fonts if 'Bold' in f), next(f for f in fonts if 'Regular' in f)
F = lambda p, s: ImageFont.truetype(p, s, index=1)
src = lambda n: Image.open(os.path.join(SRC, n)).convert('RGB')

def sheet(name, title, sub, items, h):
    """items = (그림, 제목, 왼쪽 위치, 너비)"""
    W = Image.new('RGB', (3200, h), 'white'); d = ImageDraw.Draw(W)
    d.text((120, 50), title, font=F(BOLD, 68), fill='#1f2328'); d.text((120, 150), sub, font=F(REG, 38), fill='#5b6470')
    for im, cap, x, w in items:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        d.text((x, 235), cap, font=F(BOLD, 46), fill='#1f2328'); W.paste(im, (x, 315))
        d.rectangle((x - 2, 313, x + w + 1, 315 + im.height + 1), outline='#9aa1ab', width=3)
    W.save(os.path.join(OUT, name + '.png'))

a = src('프로그램화면_로컬AI선택.png').crop((2, 525, 628, 935))
sheet('09_프로그램_화면', 'AutoDraft KS 화면', '전에 만든 하우징 도면을 불러온 모습. ‘로컬 비전 모델’ 칸에서 학습한 모델을 고른다',
      [(src('프로그램화면_전체.png'), '3D 모델과 자동으로 그린 도면', 120, 1880), (a, 'AI 고르는 칸', 2080, 1000)], 1530)
hs, ge = src('수정전후_하우징위치도.png'), src('수정전후_기어치수.png')
sheet('10_도면_오류_수정', '이번에 함께 고친 도면 오류', '왼쪽이 고치기 전, 오른쪽이 고친 뒤. 프로그램 미리보기 도면이며 실제 CATIA·SolidWorks 출력은 아직 확인하지 않았다',
      [(hs.crop((0, 60, hs.width, hs.height)), '빠졌던 위치도 2개와 6H 표기를 되살림', 120, 1740), (ge.crop((0, 60, ge.width, ge.height)), '치수 28.3이 중심선과 겹치던 것을 옮김', 1940, 1140)], 1190)
def relabel(i):
    """원본의 '이번 학습 전'과 바닥 설명을 README와 같은 말로 바꾼다."""
    d = ImageDraw.Draw(i)
    d.rectangle((26, 66, 330, 98), fill='white'); d.text((28, 79), '4B 엘리스 중간 모델', font=F(BOLD, 21), fill='#17181c', anchor='lm')
    y = i.height - 46
    d.rectangle((1150, y - 16, 1610, y + 16), fill='white'); d.text((1592, y), '최종 시험 팀 도면 · 채점 때 모델이 낸 답을 그대로 그림', font=F(REG, 17), fill='#6b7078', anchor='rm')
for n, o, bottom in (('비교1_정상조각_4B', '11_답_비교_오경보', None), ('비교2_결함조각_4B', '12_답_비교_결함찾기', None), ('비교4_놓친예_4B', '13_답_비교_놓친예', 520)):
    i = src(n + '.png')
    if bottom:
        k = Image.new('RGB', (i.width, bottom + 70), 'white'); k.paste(i.crop((0, 0, i.width, bottom)), (0, 0)); k.paste(i.crop((0, i.height - 70, i.width, i.height)), (0, bottom)); i = k
    relabel(i)
    i.save(os.path.join(OUT, o + '.png'))
