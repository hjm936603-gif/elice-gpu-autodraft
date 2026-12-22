"""README·노션 본문에 쓰는 핵심 그림을 그린다. 값은 모두 README의 표(실측)와 같다."""
import os, cairosvg
D = os.path.dirname(os.path.abspath(__file__))
W, H = 1600, 765
FONT = "Noto Sans CJK KR, sans-serif"
INK, SUB, GRID, OLD = '#1f2328', '#5b6470', '#e5e7eb', '#aeb5bf'
C = {'4B': '#f47230', '2B': '#257de0', '8B': '#00a383'}

def T(x, y, s, size=18, fill=INK, anchor='start', bold=False):
    s = s.replace('&', '&amp;').replace('<', '&lt;')
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"' + (' font-weight="700"' if bold else '') + f'>{s}</text>'
def L(x1, y1, x2, y2, c=GRID, w=1, dash=''):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>'
def R(x, y, w, h, fill, r=0, stroke='none', sw=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w,0):.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def bar(x, y, w, h, c):
    if w < 5: return R(x, y, max(w, 2), h, c)
    return f'<path d="M{x} {y}h{w-4:.1f}q4 0 4 4v{h-8}q0 4 -4 4h-{w-4:.1f}z" fill="{c}"/>'
def dot(x, y, c, r=8): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="#fff" stroke-width="2.5"/>'
def arrow(x1, y1, x2, y2, c=SUB, w=3):
    return L(x1, y1, x2 - 10, y2, c, w) + f'<path d="M{x2} {y2}l-14 -8v16z" fill="{c}"/>'
def head(t, s): return [T(60, 62, t, 34, bold=True), T(60, 100, s, 19, SUB)]
def save(name, o, h=H):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" font-family="{FONT}">' + R(0, 0, W, h, '#fff') + '\n'.join(o) + '</svg>'
    open(os.path.join(D, name + '.svg'), 'w', encoding='utf-8').write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(D, name + '.png'), output_width=W * 2, output_height=h * 2)

# 1. 학습 전후
o = head('팀 도면을 배우기 전과 후: 헛경보는 거의 없어지고, 찾아내는 비율은 비슷하다', '봉인해 둔 팀 도면 시험(144조각, 실제 결함 72개)을 마지막에 한 번만 채점한 결과')
panels = [('종합 점수 (위치 F1)', '높을수록 좋음', {'4B': (39.8, 78.5), '2B': (37.7, 86.0)}, '크게 올랐다'),
          ('헛경보 비율', '정상 조각을 결함이라고 한 비율, 낮을수록 좋음', {'4B': (60.6, 1.4), '2B': (60.6, 0.0)}, '거의 사라졌다'),
          ('찾아낸 비율 (재현율)', '실제 결함 가운데 찾아낸 비율, 높을수록 좋음', {'4B': (73.6, 69.4), '2B': (79.2, 80.6)}, '뚜렷한 차이가 없다')]
for i, (t, s, v, msg) in enumerate(panels):
    x = 60 + i * 510; bw = 330
    o += [T(x, 172, t, 25, bold=True), T(x, 202, s, 16, SUB)]
    y = 236
    for m in ('4B', '2B'):
        a, b = v[m]
        o.append(T(x, y + 52, m, 26, bold=True))
        for k, (n, val, c) in enumerate((('전', a, OLD), ('후', b, C[m]))):
            yy = y + k * 46
            o += [T(x + 72, yy + 27, n, 18, SUB, 'end'), bar(x + 82, yy, val / 100 * bw, 38, c), T(x + 92 + val / 100 * bw, yy + 28, f'{val:.1f}%', 23, bold=k == 1)]
        y += 128
    o += [L(x + 82, 226, x + 82, 458, '#9aa1ab'), R(x, 500, 450, 56, '#f3f5f8', 8), T(x + 225, 536, msg, 22, anchor='middle', bold=True)]
o += [T(60, 622, '전 = 팀 도면을 배우기 전 모델(4B B4c10, 2B B2m3r) · 후 = 프로그램에 넣은 최종 모델(4B 평균 모델, 2B U5a)', 18, SUB),
      T(60, 654, '시험에 쓴 부품이 9종뿐이라 점수에는 오차가 있다. 95% 신뢰구간은 최종 4B 70.1~88.1%, 최종 2B 79.9~92.7%다(위치 F1).', 18, SUB),
      T(60, 686, '이 시험만으로 4B와 2B 중 어느 쪽이 더 나은지는 단정할 수 없다.', 18, SUB)]
save('01_학습_전후', o)

# 2. 전체 과정
o = head('한눈에 보는 전체 과정', '팀 PC에서 자료를 만들고, 엘리스 GPU에서 학습한 뒤, 결과를 다시 PC 프로그램에 넣었다')
steps = [('1', '도면 만들기', ['AutoDraft KS가', '3D 모델로 2D 도면을', '자동으로 그린다'], '팀 PC', '#2f5fa8'),
         ('2', '학습 자료 만들기', ['도면을 768픽셀 조각으로', '자르고, 결함 위치를', '상자로 표시한다'], '팀 PC', '#2f5fa8'),
         ('3', 'AI 학습', ['A100 GPU 2장으로', 'Qwen3-VL 2B·4B·8B를', '학습한다'], '엘리스 GPU', '#7a4fc4'),
         ('4', '시험하고 고르기', ['같은 시험지로 점수를', '재고, 가장 나은', '모델을 고른다'], '엘리스 GPU', '#7a4fc4'),
         ('5', '프로그램에 넣기', ['프로그램이 만든 도면을', '학습한 AI가 검사해', '결함을 알려 준다'], '팀 PC', '#2f5fa8')]
for i, (n, t, ls, where, c) in enumerate(steps):
    x = 60 + i * 302; w = 262
    o += [R(x, 190, w, 330, '#fff', 14, c, 3), f'<circle cx="{x+w/2}" cy="190" r="30" fill="{c}"/>', T(x + w / 2, 201, n, 30, '#fff', 'middle', True),
          T(x + w / 2, 276, t, 26, anchor='middle', bold=True)] + [T(x + w / 2, 326 + j * 32, l, 20, SUB, 'middle') for j, l in enumerate(ls)]
    o += [R(x + 56, 446, w - 112, 42, c, 21), T(x + w / 2, 474, where, 19, '#fff', 'middle', True)]
    if i < 4: o.append(arrow(x + w + 4, 355, x + 298, 355))
o += [f'<path d="M{60+3*302+131} 530V600H{60+302+131}V536" fill="none" stroke="{SUB}" stroke-width="3" stroke-dasharray="8 7"/><path d="M{60+302+131} 524l-8 14h16z" fill="{SUB}"/>',
      R(595, 578, 400, 44, '#fff'), T(795, 608, '틀린 도면을 모아 다음 학습 자료에 더한다', 21, anchor='middle', bold=True),
      T(60, 690, '사이클 = 학습 자료 전체를 한 번 다 보는 것. 자료 1만 조각을 한 번 다 보면 1사이클이다.', 18, SUB)]
save('02_전체_과정', o)

# 3. 자료를 바꾼 효과 대 반복 학습
o = head('점수를 올린 것은 반복이 아니라 새로운 종류의 자료였다', '왼쪽과 오른쪽은 시험 자료와 재는 방법이 달라 숫자끼리 직접 비교하지 않고, 오른 폭의 차이만 본다')
px, py, pw, ph = 110, 210, 610, 380
o += [T(60, 160, '같은 자료로 더 반복했을 때 (4B)', 25, bold=True), T(60, 188, '일반 도면 F1 (val_clean)', 16, SUB)]
sx = lambda v: px + (v - 0.9) / 1.5 * pw
sy = lambda v: py + ph - v / 100 * ph
for v in range(0, 101, 20): o += [L(px, sy(v), px + pw, sy(v)), T(px - 10, sy(v) + 6, str(v), 16, SUB, 'end')]
q = [(1.04, 78.3), (1.54, 74.5), (2.03, 78.5), (2.26, 76.4)]
for a, b in zip(q, q[1:]): o.append(L(sx(a[0]), sy(a[1]), sx(b[0]), sy(b[1]), C['4B'], 3.5))
for a in q: o += [dot(sx(a[0]), sy(a[1]), C['4B']), T(sx(a[0]), sy(a[1]) - 18, f'{a[1]}', 20, anchor='middle', bold=True), T(sx(a[0]), py + ph + 28, f'{a[0]}', 17, SUB, 'middle')]
o += [T(px + pw / 2, py + ph + 56, '같은 자료(build9)를 본 사이클 수', 17, SUB, 'middle'), R(60, 672, 660, 56, '#f3f5f8', 8), T(390, 708, '약 1사이클을 더 돌려도 +0.2점', 23, anchor='middle', bold=True)]
px = 890; pw = 650
o += [T(840, 160, '본 적 없던 팀 도면을 자료에 넣었을 때', 25, bold=True), T(840, 188, '팀 도면 위치 F1 (val_cad2)', 16, SUB)]
for v in range(0, 101, 20): o += [L(px, sy(v), px + pw, sy(v)), T(px - 10, sy(v) + 6, str(v), 16, SUB, 'end')]
for i, (m, a, b) in enumerate((('4B', 35.3, 76.7), ('2B', 30.7, 73.0))):
    cx = px + 165 + i * 320
    for k, (v, c) in enumerate(((a, OLD), (b, C[m]))):
        bx = cx - 92 + k * 96; h = v / 100 * ph
        o += [f'<path d="M{bx} {sy(0)}v-{h-5:.1f}q0 -5 5 -5h78q5 0 5 5v{h-5:.1f}z" fill="{c}"/>', T(bx + 44, sy(v) - 12, f'{v}', 23, anchor='middle', bold=True), T(bx + 44, py + ph + 28, ('넣기 전', '넣은 뒤')[k], 17, SUB, 'middle')]
    o.append(T(cx, py + ph + 56, m, 21, anchor='middle', bold=True))
o += [R(840, 672, 700, 56, '#f3f5f8', 8), T(1190, 708, '4B +41.3점, 2B +42.3점', 23, anchor='middle', bold=True)]
save('03_자료_효과', o)

# 4. 사이클 차트(핵심만)
o = head('학습을 거듭할수록 일반 도면 점수가 어떻게 바뀌었나', '일반 도면 F1 (val_clean 507조각) · 갈래마다 대표 지점만 골랐다. 전체 지점은 상세 차트에 있다')
px, py, pw, ph = 110, 150, 1180, 450; lo, hi = 20, 90
sx = lambda v: px + 75 + v / 6 * (pw - 75)
sy = lambda v: py + ph - (v - lo) / (hi - lo) * ph
for v in range(20, 91, 10): o += [L(px, sy(v), px + pw, sy(v)), T(px - 10, sy(v) + 6, str(v), 16, SUB, 'end')]
for v in range(0, 7): o.append(T(sx(v), py + ph + 30, '학습 전' if v == 0 else f'{v}사이클', 17, SUB, 'middle'))
lines = {'8B': [(0, 38.0), (.85, 68.6)], '4B': [(0, 28.6), (1.25, 67.0), (2.29, 78.3), (3.28, 78.5), (4.28, 80.2), (5.03, 77.9)], '2B': [(0, 25.4), (3, 72.4), (5, 73.2), (5.75, 72.6)]}
off = {('8B', 0): (-16, 7, 'end'), ('4B', 0): (-16, 4, 'end'), ('2B', 0): (-16, 14, 'end'), ('8B', .85): (0, -18, 'middle'), ('4B', 1.25): (16, 14, 'start'), ('2B', 3): (0, 34, 'middle'), ('2B', 5): (0, 34, 'middle'), ('2B', 5.75): (0, 34, 'middle')}
for m, s in lines.items():
    for a, b in zip(s, s[1:]): o.append(L(sx(a[0]), sy(a[1]), sx(b[0]), sy(b[1]), C[m], 3.5))
    for a in s:
        dx, dy, an = off.get((m, a[0]), (0, -18, 'middle'))
        o += [dot(sx(a[0]), sy(a[1]), C[m]), T(sx(a[0]) + dx, sy(a[1]) + dy, f'{a[1]:.1f}', 19, anchor=an, bold=True)]
o += [T(1310, sy(79.5), '4B', 25, C['4B'], bold=True), T(1350, sy(79.5), '최종은 두 모델의', 17, SUB), T(1350, sy(79.5) + 24, '평균으로 76.2', 17, SUB),
      T(1310, sy(70.5), '2B', 25, C['2B'], bold=True), T(1350, sy(70.5), '마지막 점이 최종', 17, SUB), T(sx(.85) + 18, sy(60), '', 1),
      T(sx(.85) - 6, sy(76.5), '8B (0.85사이클에서 멈춤)', 19, C['8B'], 'middle', True)]
o += [T(60, 672, '일반 도면 점수는 3사이클 무렵부터 거의 그대로다. 마지막 학습은 팀 도면을 배우는 단계라 이 점수는 조금 내려갔고, 팀 도면 점수가 크게 올랐다.', 18, SUB),
      T(60, 702, '2B의 3사이클은 PC에서 학습한 모델이고, 5사이클은 PC 모델과 엘리스 모델을 합친 뒤 더 학습한 모델이다. 서로 다른 자료의 사이클을 이어서 더한 값이다.', 18, SUB)]
save('04_사이클_핵심', o)

# 5. 이틀 동안의 일정
o = head('이틀 동안 한 일', '2026년 12월 21일 10:00부터 22일 12:36까지 (한국 시간)')
ev = [('21일 10:00', '엘리스 접속', '설치 오류 등\n문제 9건 해결'), ('21일 11:11', '4B·8B 동시 학습', 'GPU 2장에\n한 모델씩'), ('21일 13:12', '8B 멈춤', '느린 8B 대신\n2B를 빠르게 반복'), ('21일 밤', '자료 보강', '복제 조각을 빼고\n팀 도면 추가'),
      ('22일 04:40', '1차 본 학습 결과', '팀 도면 점수가\n크게 오름'), ('22일 10:33', '2차 학습 불합격', '채택하지 않고\n1차 모델 유지'), ('22일 11:10', '최종 시험', '4B 78.5%\n2B 86.0%'), ('22일 12:36', '프로그램에 반영', '골라서 쓸 수\n있게 넣음')]
o.append(L(125, 230, 1476, 230, '#c4c9d0', 6))
for i, (t, n, s) in enumerate(ev):
    x = 125 + i * 193; c = '#7a4fc4' if i not in (4, 6, 7) else '#0b8a5f'
    o += [dot(x, 230, c, 15), T(x, 182, t, 20, SUB, 'middle', True), T(x, 292, n, 21, anchor='middle', bold=True)] + [T(x, 326 + j * 27, l, 18, SUB, 'middle') for j, l in enumerate(s.split('\n'))]
o += [dot(70, 420, '#0b8a5f', 10), T(90, 427, '점수가 오르거나 결과를 확정한 때', 18, SUB)]
save('05_일정', o, 460)
# 8. 2B 세 단계 비교
o = head('같은 2B 모델의 세 단계: 일반 도면 시험', '일반 도면 시험지(val_clean 507조각, 결함 195개)로 채점 · 가운데 모델은 팀 PC에서 잰 값')
COL = {'a': OLD, 'b': '#8fbdf0', 'c': C['2B']}
for g, (name, sub, vals) in enumerate((('F1', '정밀도와 재현율을 합친 점수', (25.4, 72.4, 72.6)), ('정밀도', '결함이라고 한 것 중 맞은 비율', (20.5, 87.8, 79.6)),
                                       ('재현율', '실제 결함 중 찾아낸 비율', (33.3, 61.5, 66.7)), ('위치 적중', '결함 자리까지 맞힌 비율', (0.5, 44.1, 48.7)))):
    x = 60 + g * 380
    o += [T(x, 220, name, 26, bold=True), T(x, 250, sub, 18, SUB), L(x, 570, x + 320, 570, '#9aa1ab', 2)]
    for k, (v, c) in enumerate(zip(vals, COL)):
        h = v * 2.8; bx = x + 15 + k * 100
        o += [f'<path d="M{bx} 570v-{max(h-4,0):.1f}q0 -{min(4,h):.1f} 4 -{min(4,h):.1f}h76q4 0 4 {min(4,h):.1f}v{max(h-4,0):.1f}z" fill="{COL[c]}"/>', T(bx + 42, 570 - h - 10, f'{v:.1f}', 22, anchor='middle', bold=(k == 2))]
for k, (c, t) in enumerate((('a', '학습 안 한 2B'), ('b', '엘리스 전: 팀 PC에서 학습한 2B'), ('c', '엘리스 후: 최종 2B'))):
    x = (60, 280, 660)[k]; o += [R(x, 136, 22, 22, COL[c], 4), T(x + 32, 154, t, 20)]
o += [T(60, 630, '학습하지 않은 모델은 거의 쓸 수 없었고, PC 학습만으로도 일반 도면 점수는 크게 올랐다.', 21),
      T(60, 664, '엘리스에서 더 학습한 뒤 일반 도면 F1은 거의 그대로다. 정밀도는 내려가고 재현율과 위치 적중은 조금 올랐다.', 21),
      T(60, 712, 'PC 학습 모델을 엘리스에서 다시 재면 F1 69.8이다(PC는 4bit, 엘리스는 bf16으로 계산).', 18, SUB)]
save('08_2B_세단계', o)

# 14. 학습 속도
o = head('같은 양을 학습하는 데 걸린 시간', '학습 조각 1만 개를 한 번 다 보는 시간(기록한 시간으로 환산, GPU 1장 기준)')
rows = (('팀 PC', 'RTX 3060 12GB · 2B', 162, '2시간 42분', OLD), ('엘리스', 'A100 80GB · 2B', 42, '42분', C['2B']), ('엘리스', 'A100 80GB · 4B', 50, '50분', C['4B']), ('엘리스', 'A100 80GB · 8B', 83, '1시간 23분', C['8B']))
for k, (a, b, v, t, c) in enumerate(rows):
    y = 160 + k * 100
    o += [T(60, y + 26, a, 24, bold=True), T(60, y + 54, b, 19, SUB), bar(330, y, v * 6.2, 58, c), T(330 + v * 6.2 + 16, y + 39, t, 26, bold=True)]
o += [L(330, 145, 330, 535, '#9aa1ab', 2), T(60, 610, '같은 2B끼리 견주면 엘리스가 약 3.8배 빨랐다. PC에서는 학습하지 못한 4B와 8B도 PC의 2B보다 빨리 배웠다.', 21),
      T(60, 646, '엘리스에는 GPU가 2장 있어 두 모델을 동시에 학습했다. 이 그림은 GPU 1장 기준이다.', 21),
      T(60, 700, '학습 설정이 서로 달라 GPU 성능만 견준 값은 아니다.', 18, SUB)]
save('14_학습_속도', o)

# 00. 대표 비교
o = head('학습하지 않은 AI와 최종 AI의 차이', '최종 시험 종합 점수(위치 F1, %) · 팀 도면 144조각, 실제 결함 72개 · 결함의 자리까지 맞혀야 점수를 준다')
TINT = {'2B': '#8fbdf0', '4B': '#fbbd9b', '8B': '#7fd1c0'}
for g, (m, st) in enumerate((('2B', ((0.8, '학습 전', '원래 모델'), (38.8, '엘리스 전', '팀 PC에서 학습'), (86.0, '최종', '엘리스에서 학습'))),
                             ('4B', ((11.3, '학습 전', '원래 모델'), (39.8, '1차', '엘리스, 일반 도면'), (78.5, '최종', '팀 도면까지 학습'))),
                             ('8B', ((7.3, '학습 전', '원래 모델'), (43.3, '1차', '엘리스, 0.85사이클'), (None, '제외', '최종 후보 아님'))))):
    x = 60 + g * 505
    o += [T(x, 170, m, 34, C[m], bold=True), T(x + 62, 170, ('+85.2점' if m == '2B' else '+67.1점' if m == '4B' else '중간 비교용'), 26, INK if m != '8B' else SUB, bold=(m != '8B')), L(x, 560, x + 470, 560, '#9aa1ab', 2)]
    for k, (v, a, b) in enumerate(st):
        bx = x + 20 + k * 155; c = (OLD, TINT[m], C[m])[k]
        if v is None: o.append(f'<rect x="{bx}" y="440" width="120" height="118" rx="6" fill="none" stroke="#aeb5bf" stroke-width="2" stroke-dasharray="7 6"/>' + T(bx + 60, 507, '제외', 22, SUB, 'middle'))
        else:
            h = v * 3.8; r = min(4, h)
            o += [f'<path d="M{bx} 560v-{h-r:.1f}q0 -{r:.1f} {r:.1f} -{r:.1f}h{120-2*r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}v{h-r:.1f}z" fill="{c}"/>', T(bx + 60, 560 - h - 12, f'{v:.1f}', 30 if k == 2 else 24, anchor='middle', bold=(k == 2))]
        o += [T(bx + 60, 592, a, 20, anchor='middle', bold=True), T(bx + 60, 618, b, 16, SUB, 'middle')]
o += [T(60, 672, '2B 최종 모델은 PC에서 배운 것을 이어받았다. 38.8점까지는 PC 학습의 몫이고, 엘리스에서 오른 몫은 약 47점이다.', 19),
      T(60, 704, '학습 전 점수가 낮은 것은 우리 결함 기준과 답 형식을 배운 적이 없기 때문이다. 최종 2B에는 질문에 검사 규칙을 넣은 효과도 섞여 있다. 시험 부품이 9종이다.', 17, SUB),
      T(60, 732, '95% 신뢰구간은 최종 2B 79.9~92.7, 최종 4B 70.1~88.1이다. 원래 모델, PC 학습 2B, 8B는 최종 채점 뒤에 추가로 쟀다. 8B는 팀 도면을 배우지 않았다.', 17, SUB)]
save('00_대표_비교', o)

print('ok')
