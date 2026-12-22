# -*- coding: utf-8 -*-
"""학습 후 전체흐름 SVG 2장 + PNG(2배) 만들기.

사용: python make_flow.py            (같은 폴더의 flow_data.json 읽음)
숫자·문구는 모두 flow_data.json 에 있음. 학습 사이클이 끝나면 json 만 고치고 다시 실행.
양식(1600x900, 색, 화살표 marker, 번호 상자, 글꼴, 제목 띠, 구획)은 '학습 전' 그림과 같음.
글자 크기는 최소 13px.
"""
import json
import os
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))

C = {"blue": "#2f5fa8", "orange": "#d9631e", "green": "#2f9a58", "purple": "#6a4fc0",
     "amber": "#c98a0a", "navy": "#243b6b", "teal": "#1f8a8a"}
FILL = {"blue": "#eaf1fb", "orange": "#fdf0e6", "green": "#e8f6ee", "purple": "#f0ecfb",
        "amber": "#fdf5e0", "navy": "#e9edf6", "teal": "#e6f4f4"}
MARK = {"blue": "a_blue", "orange": "a_orange", "green": "a_green", "purple": "a_purple",
        "amber": "a_amber", "navy": "a_navy", "teal": "a_teal"}
FONT = "'Malgun Gothic','Apple SD Gothic Neo','Noto Sans CJK KR',sans-serif"
MONO = "Consolas,'D2Coding','Noto Sans Mono CJK KR',monospace"
GREY = "#9aa3b2"

# ---------- 글자 폭 측정 (넘침 검사) ----------
_fonts = {}
WARN = []


def _font(size, bold):
    key = (size, bold)
    if key not in _fonts:
        try:
            from PIL import ImageFont
            path = "/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc" % ("Bold" if bold else "Regular")
            _fonts[key] = ImageFont.truetype(path, size=int(round(size)), index=1)  # index 1 = KR
        except Exception:
            _fonts[key] = None
    return _fonts[key]


def tw(s, size, bold=False):
    f = _font(size, bold)
    if f is None:
        return len(s) * size * 0.9
    return f.getlength(s)


def fit(s, size, bold, maxw, where):
    w = tw(s, size, bold)
    if w > maxw:
        WARN.append("넘침 %.0f>%.0f px: [%s] %s" % (w, maxw, where, s))
    return w


def num(v, nd=1):
    return "-" if v is None else ("%.*f" % (nd, v))


class SVG:
    def __init__(self):
        self.o = []

    def add(self, s):
        self.o.append(s)

    def rect(self, x, y, w, h, rx=0, fill="#fff", stroke=None, sw=1.5, extra=""):
        st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ""
        self.add('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s"%s%s/>'
                 % (x, y, w, h, rx, fill, st, extra))

    def text(self, x, y, s, size, fill="#444", bold=False, anchor=None, mono=False, extra=""):
        a = ' text-anchor="%s"' % anchor if anchor else ""
        b = ' font-weight="%s"' % ("800" if bold == "x" else "700") if bold else ""
        m = ' font-family="%s"' % MONO if mono else ""
        self.add('<text x="%g" y="%g"%s font-size="%g"%s%s fill="%s"%s>%s</text>'
                 % (x, y, a, size, b, m, fill, extra, escape(s)))

    def path(self, d, color, dash=False, sw=2.4):
        da = ' stroke-dasharray="7 5"' if dash else ""
        self.add('<path d="%s" stroke="%s" stroke-width="%s" fill="none"%s marker-end="url(#%s)"/>'
                 % (d, C[color], sw, da, MARK[color]))

    def out(self):
        return "\n".join(self.o) + "\n</svg>\n"


def head(s):
    s.add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900" '
          'font-family="%s">' % FONT)
    s.add('<rect width="1600" height="900" fill="#ffffff"/>')
    s.add("<defs>")
    for k, mid in MARK.items():
        s.add('<marker id="%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
              'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>' % (mid, C[k]))
    s.add("</defs>")


def pills(s, main, items, title):
    w = tw(main, 15, True) + 34
    s.rect(30, 22, w, 34, 17, C["navy"], C["navy"], 2)
    s.text(30 + w / 2, 44, main, 15, "#fff", True, "middle")
    x = 30 + w + 12
    for label, col in items:
        pw = max(80, tw(label, 15, True) + 34)
        s.rect(x, 22, pw, 34, 17, "#ffffff", C[col], 2)
        s.text(x + pw / 2, 44, label, 15, C[col], True, "middle")
        x += pw + 12
    fit(title, 36, True, 1540, "제목")
    s.text(30, 110, title, 36, "#1d2b4a", "x")


def section(s, x, y, w, h, col, title, sub):
    s.rect(x, y, w, h, 12, FILL[col], C[col], 2.5)
    s.text(x + 14, y + 26, title, 18, C[col], "x")
    tx = x + 14 + tw(title, 18, True) + 12
    fit(sub, 13, False, x + w - 14 - tx, "구획 부제 " + title)
    s.text(tx, y + 26, sub, 13, "#6b7280")


def box(s, x, y, w, h, col, n, code, lines, hl=False, mono=True, where=""):
    if hl:
        s.rect(x, y, w, h, 8, "#fff", C[col], 3)
    else:
        s.rect(x, y, w, h, 8, "#fff", C[col], 1.5)
    bw = max(28, tw(n, 13, True) + 12)
    s.rect(x + 6, y + 6, bw, 20, 4, C[col])
    s.text(x + 6 + bw / 2, y + 21, n, 13, "#fff", True, "middle")
    cx = x + 6 + bw + 6
    fit(code, 14, True, x + w - 6 - cx, where + " 제목")
    s.text(cx, y + 22, code, 14, "#1d2b4a", True, mono=mono)
    for i, ln in enumerate(lines[:2]):
        fit(ln, 13, False, w - 20, where)
        s.text(x + 10, y + 40 + i * 15, ln, 13, "#444")


def grid(s, sx, sy, sw, cols, boxes, col, rows_y=None, bh=62, gap=10, x0=None, width=None, mono=True):
    x0 = sx + 14 if x0 is None else x0
    width = sw - 28 if width is None else width
    bw = (width - gap * (cols - 1)) / cols
    for i, b in enumerate(boxes):
        r, c = divmod(i, cols)
        x = x0 + c * (bw + gap)
        y = sy + 40 + r * (bh + gap)
        box(s, x, y, bw, bh, col, b[0], b[1], b[2], mono=mono and b[1].isascii(), where=b[1])


def legend(s, items):
    s.rect(30, 838, 1540, 32, 8, "#f6f7fa", "#d6dae3", 1)
    x = 44
    styles = [("navy", False), ("amber", True), ("purple", False)]
    for (col, dash), label in zip(styles, items):
        if label.startswith("실측"):
            s.text(x + 17, 859, "※", 14, C["purple"], True, "middle")
        elif col == "purple" and "막대" in label:
            s.rect(x, 848, 14, 12, 2, GREY)
            s.rect(x + 18, 848, 14, 12, 2, C["purple"])
        else:
            da = ' stroke-dasharray="6 4"' if dash else ""
            s.add('<path d="M%g,854 L%g,854" stroke="%s" stroke-width="2.4"%s marker-end="url(#%s)"/>'
                  % (x, x + 34, C[col], da, MARK[col]))
        s.text(x + 42, 859, label, 13, "#333")
        x += 42 + tw(label, 13) + 40


def footer(s, text, page):
    s.text(30, 888, text, 13, "#4b5d86")
    s.text(1570, 888, page, 13, "#4b5d86", anchor="end")


# ---------------------------------------------------------------- 1쪽
def page1(d):
    p = d["page1"]
    S = p["sections"]
    s = SVG()
    head(s)
    pills(s, p["pill_main"], p["pills"], p["title"])
    # 1행: 입력 / 도면 구성 / CAD
    for key, x, col in (("input", 30, "blue"), ("layout", 550, "orange"), ("cad", 1070, "green")):
        sec = S[key]
        section(s, x, 135, 500, 268, col, sec["title"], sec["sub"])
        grid(s, x, 135, 500, 2, sec["boxes"], col)
    # 2행: 검사·AI (넓힘) / 학습
    ck = S["check"]
    section(s, 30, 425, 1000, 268, "purple", ck["title"], ck["sub"])
    grid(s, 30, 425, 1000, 2, ck["boxes"], "purple", x0=44, width=410)
    # 로컬 AI 어댑터 상자 (학습 후 새로 들어간 부분)
    ad = ck["adapter"]
    ax, ay, aw, ah = 468, 465, 548, 62
    s.rect(ax, ay, aw, ah, 8, "#f7f4ff", C["purple"], 3)
    s.rect(ax + 6, ay + 6, 30, 20, 4, C["amber"])
    s.text(ax + 21, ay + 21, ad[0], 13, "#fff", True, "middle")
    fit(ad[1], 14, True, aw - 54, "어댑터 제목")
    s.text(ax + 44, ay + 22, ad[1], 14, "#1d2b4a", True)
    for i, ln in enumerate(ad[2]):
        fit(ln, 13, False, aw - 20, "어댑터")
        s.text(ax + 10, ay + 40 + i * 15, ln, 13, "#444")
    # 효과 막대
    ef = p["effect"]
    px, py, pw, ph = 468, 533, 548, 154
    s.rect(px, py, pw, ph, 8, "#fff", C["purple"], 1.5)
    fit(ef["title"], 14, True, pw - 20, "효과 제목")
    s.text(px + 10, py + 19, ef["title"], 14, "#1d2b4a", True)
    s.text(px + pw - 10, py + 19, ef["sub"], 13, "#6b7280", anchor="end")
    if tw(ef["title"], 14, True) + tw(ef["sub"], 13) + 30 > pw:
        WARN.append("효과 제목과 부제가 겹침")
    lx, bx0, bmax = px + 10, px + 182, 160
    for i, (name, b, a, kind) in enumerate(ef["rows"]):
        y = py + 27 + i * 19
        fit(name, 13, False, bx0 - lx - 6, "효과 지표")
        s.text(lx, y + 14, name, 13, "#333")
        s.rect(bx0, y + 2, max(1.5, bmax * b / 100.0), 6, 2, GREY)
        s.rect(bx0, y + 9, max(1.5, bmax * a / 100.0), 6, 2, C["purple"])
        txt = "%s%% → %s%%" % (num(b), num(a))
        s.text(bx0 + bmax + 12, y + 14, txt, 13, "#1d2b4a", True)
        better = (a > b) if kind == "high" else (a < b)
        diff = a - b
        s.text(px + pw - 10, y + 14, "%+.1f%%p" % diff, 13, C["green"] if better else "#c0392b", True,
               anchor="end")
    s.text(px + 10, py + ph - 9, "※ " + ef["pending"], 13, "#8a8f99")
    fit("※ " + ef["pending"], 13, False, pw - 20, "측정 안 함")

    lr = S["learn"]
    section(s, 1050, 425, 520, 268, "amber", lr["title"], lr["sub"])
    grid(s, 1050, 425, 520, 2, lr["boxes"], "amber")
    # 3행: 화면·실행
    ap = S["app"]
    section(s, 30, 708, 1540, 110, "navy", ap["title"], ap["sub"])
    grid(s, 30, 708, 1540, 5, ap["boxes"], "navy", bh=58)
    # 화살표
    s.path("M280,403 L280,425", "blue")
    s.path("M800,403 L800,425", "orange")
    s.path("M1320,403 L1320,425", "green")
    s.path("M530,270 L550,270", "blue")
    s.path("M1050,270 L1070,270", "orange")
    s.path("M1030,640 L1050,640", "purple", dash=True)      # 검사 → 학습
    s.path("M1050,496 L1020,496", "amber", dash=True)       # 학습 → 어댑터 반영
    s.path("M380,693 L380,708", "purple")
    s.path("M1160,693 L1160,708", "amber")
    legend(s, p["legend"])
    footer(s, p["footer"], p["page_no"])
    return p["file"], s.out()


# ---------------------------------------------------------------- 2쪽
def page2(d):
    p = d["page2"]
    S = p["sections"]
    s = SVG()
    head(s)
    pills(s, p["pill_main"], p["pills"], p["title"])
    for key, x, w, col in (("pc", 30, 480, "blue"), ("elice", 540, 500, "orange"), ("train", 1070, 500, "green")):
        sec = S[key]
        section(s, x, 135, w, 268, col, sec["title"], sec["sub"])
        grid(s, x, 135, w, 2, sec["boxes"], col)

    # 평가·비교 표
    ev = S["eval"]
    et = p["eval_table"]
    ex, ey, ew = 30, 425, 900
    section(s, ex, ey, ew, 268, "purple", ev["title"], ev["sub"])
    tx, ty, tw_ = 44, 465, 872
    s.rect(tx, ty, tw_, 134, 8, "#fff", C["purple"], 1.5)
    s.rect(tx + 6, ty + 6, 28, 20, 4, C["purple"])
    s.text(tx + 20, ty + 21, et["badge"], 13, "#fff", True, "middle")
    widths = [150, 210, 92, 92, 92, 100, 100]
    xs = [tx + 42]
    for wv in widths[:-1]:
        xs.append(xs[-1] + wv)
    for j, h in enumerate(et["cols"]):
        anc = None if j < 2 else "middle"
        xx = xs[j] if j < 2 else xs[j] + widths[j] / 2
        s.text(xx, ty + 21, h, 14, "#1d2b4a", True, anc)
    s.add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#d6cff0" stroke-width="1.5"/>'
          % (tx + 8, ty + 32, tx + tw_ - 8, ty + 32))
    best = {}
    for j in range(2, 7):
        vals = [r[j] for r in et["rows"] if r[j] is not None]
        best[j] = max(vals) if vals else None
    for i, r in enumerate(et["rows"]):
        y = ty + 58 + i * 30
        if i % 2 == 1:
            s.rect(tx + 8, y - 20, tw_ - 16, 28, 4, "#f7f5fd")
        s.text(xs[0], y, r[0], 14, "#1d2b4a", True)
        fit(r[1], 13, False, widths[1] - 8, "평가 자료")
        s.text(xs[1], y, r[1], 13, "#444")
        for j in range(2, 7):
            v = r[j]
            isb = v is not None and v == best[j]
            s.text(xs[j] + widths[j] / 2, y, (num(v) + "%") if v is not None else "-", 14,
                   C["purple"] if isb else "#333", bool(isb), "middle")
    for i, n in enumerate(et["notes"]):
        fit(n, 13, False, tw_ - 20, "평가 주석")
        s.text(tx + 4, ty + 162 + i * 22, n, 13,
               "#c0392b" if n.startswith("⚠") else "#555", bool(n.startswith("⚠")))

    # 회수·시간 비교
    rt = S["ret"]
    rx, rw = 950, 620
    section(s, rx, 425, rw, 268, "amber", rt["title"], rt["sub"])
    grid(s, rx, 425, rw, 2, rt["boxes"], "amber", mono=False)
    tt = p["time_table"]
    qx, qy, qw, qh = rx + 14, 537, rw - 28, 144
    s.rect(qx, qy, qw, qh, 8, "#fff", C["amber"], 1.5)
    fit(tt["title"], 14, True, qw - 20, "시간 제목")
    s.text(qx + 10, qy + 19, tt["title"], 14, "#1d2b4a", True)
    cw = [222, 80, 130, 0]
    cx = [qx + 10]
    for wv in cw[:-1]:
        cx.append(cx[-1] + wv)
    for j, h in enumerate(tt["cols"]):
        s.text(cx[j], qy + 40, h, 13, "#6b7280", True)
    for i, r in enumerate(tt["rows"]):
        y = qy + 62 + i * 21
        for j, v in enumerate(r):
            fit(v, 13, j == 3, (cw[j] or 120) - 6, "시간표")
            s.text(cx[j], y, v, 13, C["green"] if (j == 3 and i > 0) else "#333", j in (0, 3))
    fit(tt["note"], 13, False, qw - 20, "시간 주석")
    s.text(qx + 10, qy + qh - 10, tt["note"], 13, "#8a8f99")

    # 3행: 이어 학습 · 같은 사이클 평가
    ct = S["cont"]
    co = p["continue"]
    section(s, 30, 708, 1540, 110, "navy", ct["title"], ct["sub"])
    n = 1 + len(co["epochs"])
    bw = (1540 - 28 - 10 * (n - 1)) / n
    bx = 44
    lines = ["%s %s · %s · %s" % (r[0], r[1], r[2], r[3]) for r in co["runs"]]
    box(s, bx, 748, bw, 62, "navy", "완료", "이어 학습", lines, mono=False, where="이어 학습")
    for k, ep in enumerate(co["epochs"]):
        x = bx + (k + 1) * (bw + 10)
        ls = []
        for r in co["runs"]:
            v = co["same_epoch_eval"][r[4]].get(ep)
            if v is None:
                ls.append("%s (%s): %s" % (r[0], r[4], co["pending_text"]))
            elif isinstance(v, dict):
                ls.append("%s: F1 %s · 재현 %s" % (r[0], num(v.get("f1")), num(v.get("recall"))))
            else:
                ls.append("%s: %s %s%%" % (r[0], co["metric"], num(v)))
        box(s, x, 748, bw, 62, "navy", ep, "%s사이클 체크포인트" % ep, ls, mono=False, where="사이클 " + ep)
    # 화살표
    s.path("M510,270 L540,270", "blue")
    s.path("M1040,270 L1070,270", "orange")
    s.path("M1110,403 L1110,414 L700,414 L700,425", "green")   # 학습 → 평가
    s.path("M930,560 L950,560", "purple")                       # 평가 → 회수
    s.path("M380,693 L380,708", "purple", dash=True)
    s.path("M1320,403 L1320,425", "green")                      # 학습 → 회수
    s.path("M1160,693 L1160,708", "amber", dash=True)
    legend(s, p["legend"])
    footer(s, p["footer"], p["page_no"])
    return p["file"], s.out()


def render_png(svg_path, png_path):
    try:
        import cairosvg
        # PNG 렌더용: 한글 글꼴(Noto Sans CJK KR)을 먼저 찾게 바꿈 (SVG 파일 자체는 원본 양식 그대로)
        src = open(svg_path, encoding="utf-8").read()
        src = src.replace(FONT, "'Noto Sans CJK KR',sans-serif").replace(MONO, "'Noto Sans Mono CJK KR',monospace")
        cairosvg.svg2png(bytestring=src.encode("utf-8"), write_to=png_path, output_width=3200, output_height=1800)
        return "cairosvg"
    except ImportError:
        import subprocess
        subprocess.run(["rsvg-convert", "-w", "3200", "-h", "1800", "-o", png_path, svg_path], check=True)
        return "rsvg-convert"


def main():
    data = json.load(open(os.path.join(HERE, "flow_data.json"), encoding="utf-8"))
    for fn in (page1, page2):
        name, svg = fn(data)
        sp = os.path.join(HERE, name + ".svg")
        pp = os.path.join(HERE, name + ".png")
        with open(sp, "w", encoding="utf-8") as f:
            f.write(svg)
        tool = render_png(sp, pp)
        print("만듦:", sp, "/", os.path.basename(pp), "(%s)" % tool)
    if WARN:
        print("글자 넘침 경고 %d건:" % len(WARN))
        for w in WARN:
            print("  -", w)
        return 1
    print("글자 넘침 경고 0건")
    return 0


if __name__ == "__main__":
    sys.exit(main())
