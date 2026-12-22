"""progress_data.json 으로 두 차트를 그린다: 사이클별_정확도_변화, 팀도면_최종비교 (.svg, .png)"""
import json, os, cairosvg
D = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(D, 'progress_data.json'), encoding='utf-8'))
pts, cols = d['points'], d['models']
FONT = "Noto Sans CJK KR, Noto Sans CJK SC, sans-serif"
T1, T2, GRID = '#1f2328', '#6b7280', '#e5e7eb'
SIZE = {'2B': '#257de0', '4B': '#f47230', '8B': '#00a383'}
NAME = {('4B 이어', 4.28): '4B B4c10', ('4B 이어', 5.03): '4B U5a s1290', ('4B 이어', 5.28): '4B U5a 끝', ('4B U5b', 5.28): '4B U5b (미채택)',
        ('4B 평균', 6.3): '최종 4B (평균)', ('2B 평균', 6.3): '2B 평균 (미채택)', ('2B 합침', 5): '2B B2m3r', ('2B 합침', 5.75): '최종 2B (U5a s1290)',
        ('2B 합침', 6): '2B U5a 끝', ('P2 팔A', 5.5): '2B P2 팔A', ('P2 팔B', 5.5): '2B P2 팔B', ('2B U5b', 5.75): '2B U5b (미채택)',
        ('2B 이어', 4): '2B B2r6c', ('2B', 5): '2B B2r2c', ('2B', 4): '2B B2r1'}
# 이름표 위치 (dx, dy, 정렬). 기본은 오른쪽 위
ZOOM = {('4B 이어', 4.28): (12, -10, 'start'), ('4B 이어', 5.03): (12, -12, 'start'), ('4B 이어', 5.28): (14, 5, 'start'), ('4B U5b', 5.28): (14, 5, 'start'),
        ('4B 평균', 6.3): (0, -20, 'middle'), ('2B 평균', 6.3): (0, 24, 'middle'), ('2B 합침', 5): (-14, 2, 'end'), ('2B 합침', 5.75): (18, 6, 'start'),
        ('2B 합침', 6): (12, 16, 'start'), ('P2 팔A', 5.5): (12, -6, 'start'), ('P2 팔B', 5.5): (12, 18, 'start'), ('2B U5b', 5.75): (0, 26, 'middle'),
        ('2B 이어', 4): (14, -2, 'start'), ('2B', 5): (-12, 20, 'end'), ('2B', 4): (14, 18, 'start')}
OVER = {('8B', .85): (-10, -8, 'end'), ('2B', 1): (-10, 26, 'end'), ('4B', 1.25): (12, 20, 'start'), ('4B', 1.8): (-2, -20, 'end'), ('2B', 2): (0, 26, 'middle'),
        ('4B', 2.29): (0, -14, 'middle'), ('4B', 2.79): (0, -14, 'middle'), ('4B', 3.28): (0, -14, 'middle'), ('4B', 3.51): (4, 20, 'start'), ('2B', 3): (14, 26, 'middle'),
        ('2B', 4.72): (12, 6, 'start')}

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')
def text(x, y, s, size=15, fill=T1, anchor='start', bold=False, halo=False):
    h = ' stroke="#fff" stroke-width="4" paint-order="stroke" stroke-linejoin="round"' if halo else ''
    body = f'x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}"' + (' font-weight="700"' if bold else '')
    back = f'<text {body} fill="#fff"{h}>{esc(s)}</text>' if halo else ''
    return back + f'<text {body} fill="{fill}">{esc(s)}</text>'
def star(x, y, r, c):
    import math
    q = ' '.join(f'{x+(r if i%2==0 else r*.45)*math.sin(i*math.pi/5):.1f},{y-(r if i%2==0 else r*.45)*math.cos(i*math.pi/5):.1f}' for i in range(10))
    return f'<polygon points="{q}" fill="{c}" stroke="{T1}" stroke-width="1.5" stroke-linejoin="round"/>'
def mark(p, x, y, r=6):
    c = cols[p['model']]
    if p.get('final'): return star(x, y, r * 2.1, c)
    if p['est']: return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r-.5}" fill="#fff" stroke="{c}" stroke-width="2.5"/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="#fff" stroke-width="2"/>'
def save(name, o, w, h):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}"><rect width="{w}" height="{h}" fill="#fff"/>' + '\n'.join(o) + '</svg>'
    open(os.path.join(D, name + '.svg'), 'w', encoding='utf-8').write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(D, name + '.png'), output_width=w * 2, output_height=h * 2)

def panel(o, key, title, px, py, pw, ph, x0, x1, lo, hi, step, ticks, labels, sub=''):
    sx = lambda x: px + (x - x0) / (x1 - x0) * pw
    sy = lambda v: py + ph - (v - lo) / (hi - lo) * ph
    o.append(text(px, py - 18, title, 20, bold=True) + (text(px + pw, py - 18, sub, 14, T2, 'end') if sub else ''))
    v = lo
    while v <= hi + .01:
        o.append(f'<line x1="{px}" y1="{sy(v):.1f}" x2="{px+pw}" y2="{sy(v):.1f}" stroke="{GRID}"/>' + text(px - 8, sy(v) + 5, f'{v:g}', 14, T2, 'end')); v += step
    for x, s in ticks: o.append(text(sx(x), py + ph + 24, s, 14, T2, 'middle'))
    vis = lambda p: p[key] is not None and x0 <= p['x'] <= x1 and lo <= p[key] <= hi
    for m in cols:
        if m in ('4B 평균', '2B 평균'): continue
        s = sorted((p for p in pts if p['model'] == m and p[key] is not None), key=lambda p: p['x'])
        for a, b in zip(s, s[1:]):
            if not (vis(a) and vis(b)): continue
            dash = ' stroke-dasharray="7 6"' if a['est'] or b['est'] else ''
            op = ' opacity=".45"' if 'U5b' in m else ''
            o.append(f'<line x1="{sx(a["x"]):.1f}" y1="{sy(a[key]):.1f}" x2="{sx(b["x"]):.1f}" y2="{sy(b[key]):.1f}" stroke="{cols[m]}" stroke-width="2.5"{dash}{op}/>')
    for p in sorted(pts, key=lambda p: bool(p.get('final'))):
        if vis(p): o.append(mark(p, sx(p['x']), sy(p[key])))
    for p in pts:
        if not vis(p) or p.get('nolabel'): continue
        k = labels(p)
        if not k: continue
        dx, dy, an, s = k
        o.append(text(sx(p['x']) + dx, sy(p[key]) + dy, s, 16 if p.get('final') else 14, T1, an, bold=bool(p.get('final')), halo=True))
    return sx, sy

# 1) 사이클별 정확도 변화
W, H = 1600, 1290
o = [text(60, 50, '학습 전(0사이클)부터 사이클이 늘 때의 정확도 변화', 30, bold=True),
     text(60, 82, '가로축 = 누적 학습 사이클(서로 다른 학습 자료의 사이클을 이어서 더한 값) · 모든 값은 같은 일반 도면 검증 자료 val_clean 507조각', 17, T2)]
x = 60
for n, c in SIZE.items():
    o.append(f'<line x1="{x}" y1="112" x2="{x+30}" y2="112" stroke="{c}" stroke-width="3"/><circle cx="{x+15}" cy="112" r="6" fill="{c}" stroke="#fff" stroke-width="2"/>' + text(x + 40, 118, n, 17)); x += 95
o.append(star(x + 12, 112, 12, '#9aa1ab') + text(x + 32, 118, '최종 모델', 17)); x += 135
o.append(f'<line x1="{x}" y1="112" x2="{x+30}" y2="112" stroke="{T2}" stroke-width="2.5" stroke-dasharray="7 6"/><circle cx="{x+15}" cy="112" r="5.5" fill="#fff" stroke="{T2}" stroke-width="2.5"/>' + text(x + 40, 118, '추정', 17))
start = {}
ys = []
for p in sorted((p for p in pts if p['x'] == 0), key=lambda p: -p['F1']): start[p['model']] = p
def over(p):
    k = (p['model'], p['x'])
    if p['x'] == 0: return (14, {'8B': 5, '4B': -2, '2B': 14}[p['model']], 'start', f"{p['model']} {p['F1']:.1f}")
    if k in OVER: dx, dy, an = OVER[k]; return dx, dy, an, f"{p['model']} {p['F1']:.1f}" + ('(추정)' if p['est'] else '')
cyc = [(0, '학습 전')] + [(i, f'{i}사이클') for i in range(1, 7)]
sx, sy = panel(o, 'F1', 'F1 (%) · 전체 흐름', 90, 190, 660, 430, 0, 6.6, 20, 90, 10, cyc, over)
o.append(f'<rect x="{sx(3.85):.1f}" y="{sy(82):.1f}" width="{sx(6.55)-sx(3.85):.1f}" height="{sy(69.5)-sy(82):.1f}" fill="none" stroke="{T2}" stroke-width="1.5" stroke-dasharray="4 4" rx="6"/>' + text(sx(6.55), sy(82) - 8, '오른쪽에 확대', 14, T2, 'end'))
def zoom(p):
    k = (p['model'], p['x'])
    if k in ZOOM: dx, dy, an = ZOOM[k]; return dx, dy, an, f"{NAME[k]} {p['F1']:.1f}"
panel(o, 'F1', 'F1 (%) · 4사이클 뒤 확대', 850, 190, 690, 430, 3.85, 6.65, 69, 82, 1, [(4, '4사이클'), (5, '5사이클'), (5.75, '5.75'), (6.3, '평균(추가 학습 없음)')], zoom)
def ends(key):
    last = {}
    for p in pts:
        if p[key] is None: continue
        s = p['model'][:2] if p['model'][0] in '248' else None
        if p['model'] in ('4B 이어', '8B') or (p['model'] == '2B 합침'): last[p['model']] = p
    def f(p):
        if p['x'] == 0: return None
        m = p['model']
        if m == '8B': return (-4, -14, 'middle', f'8B {p[key]:.1f}')
        if last.get(m) is p: return (0 if key != 'P' else 10, 24 if key == 'P' else -14, 'middle' if key != 'P' else 'start', f"{'4B B4c10' if m=='4B 이어' else '2B B2m3r' if m=='2B 합침' else '8B'} {p[key]:.1f}") if m != '2B 합침' else (None if key == 'P' else (10, 30, 'start', f'2B B2m3r {p[key]:.1f}'))
    return f
for i, (k, t, lo, hi) in enumerate([('P', '정밀도 (%)', 10, 100), ('R', '재현율 (%)', 20, 100), ('box', '상자 적중 (%)', 0, 70)]):
    px = 90 + i * 505
    sx, sy = panel(o, k, t, px, 730, 430, 300, 0, 6.6, lo, hi, 10 if hi - lo < 80 else 20, [(0, '학습 전')] + [(j, str(j)) for j in range(1, 7)], ends(k))
    z = sorted((p for p in pts if p['x'] == 0), key=lambda p: -p[k]); prev = -99
    for p in z:
        y = max(sy(p[k]) + 5, prev + 17); prev = y
    n = len(z); y = min(sy(z[0][k]) + 5, sy(lo) - 6 - 17 * (n - 1)) if sy(z[0][k]) > sy(lo) - 17 * n else None
    for j, p in enumerate(z):
        yy = (y + 17 * j) if y else (sy(p[k]) + 5)
        o.append(text(sx(0) + 14, yy, f"{p['model']} {p[k]:.1f}", 14, halo=True))
for i, s in enumerate([
    "별표 = 최종 모델. 4B는 U5a·U5b 가중치 평균(76.2), 2B는 U5a s1290(72.6). 최종 선택은 이 점수가 아니라 팀 도면 점수로 했다(팀도면_최종비교 차트).",
    "2B 1·2사이클은 PC 기록이 없어 추정. 엘리스 1판(4)·2판(5)은 PC 3사이클에서 이어 학습한 것이 아니라 새로 시작했고, 학습량 비교를 위해 이어 붙였다.",
    "2B 4.72사이클(52.2)은 학습률이 아직 높은 중간 지점이라 재현율이 낮고, 1사이클 끝에서 회복한 것으로 추정한다. 8B는 0.85사이클 뒤 학습을 멈췄다.",
    "학습 전 8B의 재현율 98.3은 거의 모든 조각을 결함으로 답한 결과(오진 374건). 정밀도·재현율·상자 적중은 기록이 있는 지점만 그렸다."]):
    o.append(text(60, 1110 + i * 28, '※ ' + s, 16, T2))
save('사이클별_정확도_변화', o, W, 1220)

# 2) 팀 도면 최종 비교
W, H = 1600, 640
t = d['team']
o = [text(60, 50, '팀 도면에서 본 최종 모델: 위치까지 맞힌 F1 (%)', 30, bold=True),
     text(60, 82, '진한 막대 = 최종 모델 · 연한 막대 = 채택하지 않은 비교 모델 · 회색 막대 = 팀 도면을 배우기 전 모델', 17, T2)]
for i, (key, title) in enumerate([('val_cad2', 'val_cad2 · 모델을 고를 때 쓴 검증 자료 (690조각)'), ('test_cad2', 'test_cad2 · 마지막에 한 번만 잰 시험 자료 (144조각)')]):
    px, y = 60 + i * 780, 140
    o.append(text(px, y, title, 19, bold=True)); y += 22
    bx, bw = px + 175, 440
    for m in ('4B', '2B'):
        y += 16; o.append(text(px, y + 20, m, 20, SIZE[m] if False else T1, bold=True))
        for row in t[key][m]:
            n, v = row[0], row[1]; fin = '최종' in n
            c = '#b4bac3' if n.startswith('이전') else SIZE[m]
            o.append(text(bx - 10, y + 20, n, 15, T1, 'end', bold=fin))
            w = v / 100 * bw
            o.append(f'<path d="M{bx} {y+2}h{w-4:.1f}q4 0 4 4v18q0 4 -4 4h-{w-4:.1f}z" fill="{c}"' + ('' if fin or n.startswith('이전') else ' opacity=".4"') + '/>')
            lx = bx + w
            if len(row) == 4:
                a, b = bx + row[2] / 100 * bw, bx + row[3] / 100 * bw
                o.append(f'<path d="M{a:.1f} {y+15}H{b:.1f}M{a:.1f} {y+9}v12M{b:.1f} {y+9}v12" stroke="{T1}" stroke-width="1.5" fill="none"/>'); lx = b
            o.append(text(lx + 10, y + 21, f'{v:.1f}', 17, bold=fin)); y += 38
    o.append(f'<line x1="{bx}" y1="165" x2="{bx}" y2="{y}" stroke="#9aa1ab"/>')
for i, s in enumerate(["가는 선은 품번 묶음 95% 신뢰구간(test_cad2). 품번이 9개뿐이고 두 자료에서 4B·2B 순서가 반대라, 4B와 2B 중 어느 쪽이 나은지는 단정할 수 없다.",
                       "val_cad2는 여러 모델을 비교해 고르는 데 썼으므로 최종 4B의 점수가 실제보다 조금 높게 잡혔을 수 있다."]):
    o.append(text(60, 578 + i * 28, '※ ' + s, 16, T2))
save('팀도면_최종비교', o, W, H)
print('ok')
