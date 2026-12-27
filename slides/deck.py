# -*- coding: utf-8 -*-
"""3학년부 연수 슬라이드 공통 도우미. 좌표는 1920x1080 px 기준, 글자 크기는 px(= 2 × pt)."""
import math
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

PX = 6350
def px(v): return Emu(int(v * PX))
def rgb(h): h = h.lstrip('#'); return RGBColor(int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16))

INK, GREEN, DARK, YEL, PAPER = '#173126', '#1F5E46', '#14291F', '#F4C21B', '#F3F5F0'
MUTED, LINE, SOFT, SOFTY, WHITE, CODEBG = '#5B6B63', '#D6DED4', '#E3EDE5', '#FFF3C4', '#FFFFFF', '#112219'
RED_SOFT = '#FBE3DC'
KR, MONO = 'Noto Sans KR', 'Roboto Mono'


def B(t, **o): o.setdefault('bold', True); return (t, o)
def N(t, **o): return (t, o)
def C(t, **o): o.setdefault('font', MONO); o.setdefault('color', GREEN); o.setdefault('bold', True); return (t, o)


def as_paras(x):
    """str → [str], 런 목록(한 문단) → [런 목록], 문단 목록은 그대로."""
    if isinstance(x, list):
        return [x] if x and isinstance(x[0], tuple) else x
    return [x]


def plain(p):
    if isinstance(p, str): return p
    return ''.join(t for t, _ in p)


def units(s, size):
    """한 줄 너비 추정(px)."""
    u = 0
    for ch in s:
        o = ord(ch)
        if ch == ' ': u += 0.3
        elif o < 128: u += 0.56 if ch.isupper() or ch.isdigit() else 0.5
        else: u += 1.0
    return u * size


def n_lines(paras, size, width):
    paras = as_paras(paras)
    n = 0
    for p in paras:
        for seg in plain(p).split('\n'):
            n += max(1, math.ceil(units(seg, size) / max(width, 1) - 0.02))
    return n


def text_h(paras, size, width, lh=1.3, sp=0):
    paras = as_paras(paras)
    return n_lines(paras, size, width) * size * lh * 1.08 + sp * 0.5 * max(0, len(paras) - 1)


class Deck:
    def __init__(self, tag):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = px(1920), px(1080)
        self.tag = tag
        self.n = 0

    def save(self, path): self.prs.save(path)

    # 기본 도형 ---------------------------------------------------------
    def new(self, dark=False):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self.n += 1
        self.bg(s, DARK if dark else PAPER)
        return s

    def bg(self, s, color):
        f = s.background.fill; f.solid(); f.fore_color.rgb = rgb(color)

    def box(self, s, x, y, w, h, fill=None, line=None, r=0.06, lw=2, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
        sh = s.shapes.add_shape(shape if r else MSO_SHAPE.RECTANGLE, px(x), px(y), px(w), px(h))
        if r and shape == MSO_SHAPE.ROUNDED_RECTANGLE: sh.adjustments[0] = r
        if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
        else: sh.fill.background()
        if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
        else: sh.line.fill.background()
        sh.shadow.inherit = False
        return sh

    def text(self, s, x, y, w, h, runs, size=30, color=INK, bold=False, font=KR, align='l', anchor='t', lh=1.3, sp=0):
        tb = s.shapes.add_textbox(px(x), px(y), px(w), px(h))
        tf = tb.text_frame; tf.word_wrap = True
        for m in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'): setattr(tf, m, 0)
        tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
        paras = as_paras(runs)
        for i, p in enumerate(paras):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
            para.line_spacing = lh
            if sp and i: para.space_before = Pt(sp / 2)
            segs = p if isinstance(p, list) else [(p, {})]
            for t, o in segs:
                r = para.add_run(); r.text = t
                f = r.font; f.name = o.get('font', font); f.size = Pt(o.get('size', size) / 2)
                f.bold = o.get('bold', bold); f.color.rgb = rgb(o.get('color', color))
        return tb

    def notes(self, s, t): s.notes_slide.notes_text_frame.text = t

    def arrow(self, s, x, y, w=50, h=40, color=YEL):
        sh = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, px(x), px(y), px(w), px(h))
        sh.fill.solid(); sh.fill.fore_color.rgb = rgb(color); sh.line.fill.background(); sh.shadow.inherit = False

    def chip(self, s, x, y, w, h, t, fill=SOFT, color=INK, size=26, bold=True, font=KR):
        self.box(s, x, y, w, h, fill=fill, r=0.5)
        self.text(s, x, y, w, h, t, size=size, color=color, bold=bold, align='c', anchor='m', font=font)

    def badge(self, s, x, y, n, d=64, fill=YEL, color=INK):
        self.box(s, x, y, d, d, fill=fill, r=1, shape=MSO_SHAPE.OVAL)
        self.text(s, x, y, d, d, str(n), size=int(d * 0.5), bold=True, align='c', anchor='m', color=color)

    # 구성 요소 ---------------------------------------------------------
    def header(self, s, num, title, lead=None, time=None):
        self.box(s, 0, 0, 1920, 14, fill=GREEN, r=0)
        kx = 120
        if num is not None:
            self.chip(s, 120, 66, 110 if len(str(num)) <= 3 else 150, 52, str(num), fill=GREEN, color=WHITE, size=26)
            kx = 120
        if time:
            self.chip(s, 1640, 66, 160, 52, time, fill=SOFTY, color=INK, size=24)
        self.text(s, 120, 134, 1680, 80, title, size=56, bold=True)
        y = 226
        if lead:
            h = text_h(lead, 29, 1680, lh=1.35)
            self.text(s, 120, y, 1680, h, lead, size=29, color=MUTED, lh=1.35)
            y += h
        self.text(s, 1500, 1028, 320, 30, f'{self.tag} · {self.n}', size=22, color=MUTED, align='r')
        return y + 30

    def prompt(self, s, x, y, w, body, label='에이전트에게', size=29, h=None):
        """말로 하는 지시(복사해서 쓰는 문장) 상자. 아래 끝 y를 돌려준다."""
        paras = body.split('\n') if isinstance(body, str) else body
        bh = text_h(paras, size, w - 96, lh=1.35)
        h = h or (66 + bh + 30)
        self.box(s, x, y, w, h, fill=DARK, r=min(0.08, 40 / h))
        self.box(s, x, y + 18, 10, h - 36, fill=YEL, r=0)
        self.text(s, x + 44, y + 20, w - 80, 32, label, size=22, color=YEL, bold=True)
        self.text(s, x + 44, y + 62, w - 96, bh + 10, paras, size=size, color='#EAF2EC', lh=1.35)
        return y + h

    def cmd(self, s, x, y, w, body, label='터미널', size=28, font=MONO, lh=1.25):
        h = 52 + text_h(body, size, w - 64, lh=lh) + 22
        self.box(s, x, y, w, h, fill=CODEBG, r=min(0.1, 30 / h))
        self.text(s, x + 32, y + 14, w - 60, 28, label, size=20, color='#9FB8A8')
        self.text(s, x + 32, y + 50, w - 64, h - 56, body, size=size, color=WHITE, font=font, bold=font == MONO, lh=lh)
        return y + h

    def steps(self, s, x, y, w, items, size=29, gap=20, start=1, d=52):
        for i, it in enumerate(items):
            h = max(d, text_h(it, size, w - d - 28, lh=1.35))
            self.badge(s, x, y + 2, start + i, d=d, fill=GREEN, color=WHITE)
            self.text(s, x + d + 28, y + (d - size * 1.4) / 2 if h <= d else y, w - d - 28, h, it, size=size, lh=1.35)
            y += h + gap
        return y - gap

    def bullets(self, s, x, y, w, items, size=29, gap=14, color=INK, mark='•', mcolor=GREEN):
        for it in items:
            h = text_h(it, size, w - 44, lh=1.35)
            self.text(s, x, y, 40, size * 1.4, mark, size=size, color=mcolor, bold=True)
            self.text(s, x + 44, y, w - 44, h, it, size=size, lh=1.35, color=color)
            y += h + gap
        return y - gap

    def tip(self, s, x, y, w, body, title=None, fill=SOFTY, size=27, tcolor=INK):
        paras = as_paras(body)
        th = 44 if title else 0
        bh = text_h(paras, size, w - 72, lh=1.35, sp=8)
        h = 30 + th + bh + 30
        self.box(s, x, y, w, h, fill=fill, r=min(0.12, 30 / h))
        if title:
            self.text(s, x + 36, y + 26, w - 72, 40, title, size=size + 2, bold=True, color=tcolor)
        self.text(s, x + 36, y + 30 + th, w - 72, bh + 6, paras, size=size, lh=1.35, sp=8)
        return y + h

    def card(self, s, x, y, w, h, title, body, fill=WHITE, tcolor=INK, bcolor=INK, tsize=32, bsize=27, line=LINE):
        self.box(s, x, y, w, h, fill=fill, line=line if fill == WHITE else None, r=min(0.07, 36 / h), lw=1.5)
        th = text_h(title, tsize, w - 72, lh=1.25)
        self.text(s, x + 36, y + 30, w - 72, th, title, size=tsize, bold=True, color=tcolor, lh=1.25)
        paras = as_paras(body)
        self.text(s, x + 36, y + 30 + th + 18, w - 72, h - th - 70, paras, size=bsize, color=bcolor, lh=1.35, sp=8)

    def card_h(self, title, body, w, tsize=32, bsize=27):
        paras = as_paras(body)
        return 30 + text_h(title, tsize, w - 72, lh=1.25) + 18 + text_h(paras, bsize, w - 72, lh=1.35, sp=8) + 34

    def table(self, s, x, y, cols, header, rows, size=26, rh=64, hfill=DARK):
        W = sum(cols)
        self.box(s, x, y, W, rh, fill=hfill, r=0.15)
        cx = x
        for j, h in enumerate(header):
            self.text(s, cx + 28, y, cols[j] - 40, rh, h, size=size, bold=True, color=YEL if j else WHITE, anchor='m'); cx += cols[j]
        y += rh + 8
        k = 0
        for r in rows:
            if isinstance(r, str):  # 구역 제목
                self.text(s, x + 8, y + 4, W, 40, r, size=size - 2, bold=True, color=GREEN)
                y += 46; k = 0
                continue
            hh = max(rh, max(text_h(v, size, cols[j] - 56, lh=1.25) + 22 for j, v in enumerate(r)))
            self.box(s, x, y, W, hh, fill=WHITE if k % 2 == 0 else SOFT, r=min(0.15, 20 / hh))
            cx = x
            for j, v in enumerate(r):
                mono = j == 1 and all(ord(ch) < 128 for ch in v.replace('·', ''))
                self.text(s, cx + 28, y, cols[j] - 56, hh, v, size=size, bold=(j == 1), color=GREEN if j == 1 else INK,
                          anchor='m', font=MONO if mono else KR, lh=1.25)
                cx += cols[j]
            y += hh + 6; k += 1
        return y

    def cover(self, session, title, meta, goal, keys):
        s = self.new(dark=True)
        self.box(s, 0, 0, 1920, 14, fill=YEL, r=0)
        self.chip(s, 120, 150, 560, 64, f'3학년부 AI 에이전트 연수 · {session}', fill=YEL, size=26)
        self.text(s, 120, 262, 1680, 150, title, size=112, bold=True, color=WHITE)
        self.text(s, 124, 432, 1500, 60, meta, size=36, color=YEL, bold=True)
        self.text(s, 124, 530, 1500, 140, goal, size=32, color='#C9D8CE', lh=1.45)
        for i, t in enumerate(keys):
            self.chip(s, 120 + i * 560, 800, 520, 84, t, fill='#24402F', color=WHITE, size=29)
        self.text(s, 124, 952, 1400, 40, '강의자료 · kimjkeun.github.io/ai_class', size=24, color='#8FA89A')
        return s

    def flow(self, title, items, foot=None):
        """items: (번호, 제목, 설명, 시간)"""
        s = self.new()
        self.header(s, None, title)
        n = len(items); G = 26; W = (1680 - G * (n - 1)) / n
        for i, (k, t, d, m) in enumerate(items):
            x = 120 + i * (W + G)
            self.box(s, x, 300, W, 520, fill=WHITE, line=LINE, r=0.06, lw=1.5)
            self.badge(s, x + 30, 330, k, d=72, fill=YEL)
            self.text(s, x + 30, 430, W - 50, 110, t, size=32, bold=True, lh=1.25)
            self.text(s, x + 30, 560, W - 50, 180, d, size=25, color=MUTED, lh=1.35)
            self.chip(s, x + 30, 740, 130, 50, m, fill=SOFT, color=GREEN, size=24)
        if foot:
            self.text(s, 120, 870, 1680, 100, foot, size=28, color=INK, lh=1.4)
        return s

    def faq(self, items, title='막혔을 때'):
        s = self.new()
        self.header(s, '?', title)
        cols = 2; W = 822; G = 36
        ys = [250, 250]
        for i, (q, a) in enumerate(items):
            c = 0 if ys[0] <= ys[1] else 1
            h = self.card_h(q, a, W, tsize=28, bsize=24)
            self.card(s, 120 + c * (W + G), ys[c], W, h, q, a, tsize=28, bsize=24)
            ys[c] += h + 22
        return s, max(ys)
