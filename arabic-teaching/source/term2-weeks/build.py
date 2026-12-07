# -*- coding: utf-8 -*-
"""Build Arabic B Term-2 week decks + lesson plans from Warda's school templates."""
import copy, math, os, re, sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image
from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from content import LESSONS, STD, SKILL_AR, SKILL_FILE, EXIT_NOTE, EXIT_LINKS

TPL = os.path.join(HERE, '..', 'warda', 'l5-vocab.pptx')
PLAN_TPL = os.path.join(HERE, '..', 'warda', 'l5-vocab-plan.docx')
A = lambda n: os.path.join(HERE, 'assets', n)
CROP = lambda k: os.path.join(HERE, 'crops', k + '.jpg')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out')

PHASE_Y = {'OBJECTIVES': 1.34, 'ENGAGE': 2.37, 'EXPLORE': 3.40, 'EXPLAIN': 4.43, 'ELABORATE': 5.46, 'EVALUATE': 6.49}
PHASE_COL = {'ENGAGE': '6AA84F', 'EXPLORE': 'CC0000', 'EXPLAIN': '0B8A9A', 'ELABORATE': 'E69138', 'EVALUATE': '8E24AA'}
FONT = 'Arial'
DARK = '1F1F5C'

# content area
X0, X1, Y0, Y1 = 2.25, 13.15, 1.05, 6.95


def rgb(h):
    return RGBColor.from_string(h)


def est_lines(text, w_in, size):
    cpl = max(4, int(w_in * 72 / (size * 0.50)))
    n = 0
    for para in text.split('\n'):
        n += max(1, math.ceil(len(para) / cpl))
    return n


def fit(text, w, h, mx=28, mn=11):
    s = mx
    while s > mn:
        if est_lines(text, w - 0.2, s) * s * 1.3 / 72 + 0.12 <= h:
            break
        s -= 1
    return s


def set_text(shape, paras, size=None, color=DARK, bold=False, align='r', anchor='m', rtl=True, autosize=True):
    """paras: str or list of str / (str, dict)."""
    tf = shape.text_frame
    tf.word_wrap = True
    bp = tf._txBody.find(qn('a:bodyPr'))
    for k in ('lIns', 'rIns'):
        bp.set(k, str(Emu(Inches(0.08))))
    for k in ('tIns', 'bIns'):
        bp.set(k, str(Emu(Inches(0.04))))
    for c in list(bp):
        bp.remove(c)
    if autosize:
        etree.SubElement(bp, qn('a:normAutofit'))
    tf.vertical_anchor = {'m': MSO_ANCHOR.MIDDLE, 't': MSO_ANCHOR.TOP, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = [paras]
    paras = [(p, {}) if isinstance(p, str) else p for p in paras]
    if size is None:
        w = shape.width / 914400
        h = shape.height / 914400
        size = fit('\n'.join(p for p, _ in paras), w, h)
    first = True
    for txt, o in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        al = o.get('align', align)
        p.alignment = {'r': PP_ALIGN.RIGHT, 'c': PP_ALIGN.CENTER, 'l': PP_ALIGN.LEFT}[al]
        pPr = p._p.get_or_add_pPr()
        pPr.set('rtl', '1' if o.get('rtl', rtl) else '0')
        r = p.add_run()
        r.text = txt
        f = r.font
        f.size = Pt(o.get('size', size))
        f.bold = o.get('bold', bold)
        f.name = FONT
        f.color.rgb = rgb(o.get('color', color))
        rPr = r._r.get_or_add_rPr()
        rPr.set('lang', 'ar-AE' if o.get('rtl', rtl) else 'en-GB')
        cs = etree.SubElement(rPr, qn('a:cs'))
        cs.set('typeface', FONT)
    return size


def box(slide, x, y, w, h, fill='C9DAF8', line='3C78D8', shape=MSO_SHAPE.ROUNDED_RECTANGLE, lw=1.5, adj=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(lw)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    if adj is not None and len(sh.adjustments):
        sh.adjustments[0] = adj
    return sh


def pic_fit(slide, path, x, y, w, h, border=None):
    im = Image.open(path)
    iw, ih = im.size
    r = min(w / iw, h / ih)
    pw, ph = iw * r, ih * r
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    p = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))
    if border:
        p.line.color.rgb = rgb(border)
        p.line.width = Pt(2.25)
    return p


class Deck:
    def __init__(self):
        self.prs = Presentation(TPL)
        s2 = self.prs.slides[1]
        self.arrow_xml = None
        for sh in s2.shapes:
            if sh.name == 'Google Shape;104;p2':
                self.arrow_xml = copy.deepcopy(sh._element)
        s1 = self.prs.slides[0]
        self.tri_xml = None
        for sh in s1.shapes:
            if sh.name == 'Google Shape;93;p1':
                self.tri_xml = copy.deepcopy(sh._element)
        self.layout = s1.slide_layout
        # drop template slides
        sldIdLst = self.prs.slides._sldIdLst
        for sldId in list(sldIdLst):
            self.prs.part.drop_rel(sldId.rId)
            sldIdLst.remove(sldId)

    def new(self, phase):
        s = self.prs.slides.add_slide(self.layout)
        for ph in list(s.placeholders):
            ph._element.getparent().remove(ph._element)
        if phase == 'OBJECTIVES':
            s.shapes.add_picture(A('sidebar.png'), Inches(0), Inches(0.82), Inches(2.08), Inches(6.17))
            el = copy.deepcopy(self.tri_xml)
            s.shapes._spTree.append(el)
            s.shapes.add_picture(A('cognia.png'), Inches(12.04), Inches(6.18), Inches(1.3), Inches(1.3))
        else:
            s.shapes.add_picture(A('sidebar.png'), Inches(-0.08), Inches(0.83), Inches(1.75), Inches(6.17))
            el = copy.deepcopy(self.arrow_xml)
            off = el.find('.//' + qn('a:off'))
            off.set('x', str(Emu(Inches(1.55))))
            off.set('y', str(Emu(Inches(PHASE_Y[phase] - 0.40))))
            s.shapes._spTree.append(el)
            s.shapes.add_picture(A('emoji.gif'), Inches(1.80), Inches(0.03), Inches(0.57), Inches(0.72))
        return s

    def save(self, path):
        self.prs.save(path)


# ---------------------------------------------------------------- slide types
def header(s, chip, title, phase):
    col = PHASE_COL.get(phase, '3C78D8')
    c = box(s, 11.0, 0.10, 2.15, 0.72, fill=col, line=None, adj=0.3)
    set_text(c, chip, size=fit(chip, 2.15, 0.72, mx=20, mn=11), color='FFFFFF', bold=True, align='c')
    if title:
        t = box(s, 2.55, 0.10, 8.3, 0.80, fill='FFF2CC', line='F1C232', adj=0.25)
        set_text(t, title, size=fit(title, 8.3, 0.80, mx=22, mn=12), color='7F2704', bold=True)


def ai_box(s, text, y=6.15):
    s.shapes.add_picture(A('chatgpt.png'), Inches(2.3), Inches(y), Inches(0.82), Inches(0.82))
    b = box(s, 3.25, y + 0.03, 9.85, 0.76, fill='EAD1DC', line='A64D79', adj=0.2)
    set_text(b, text, size=fit(text, 9.85, 0.76, mx=18), color='4C1130')


def items_list(s, items, x, y, w, h, blank=False, numbered=True):
    n = len(items)
    gap = 0.15
    ih = min(1.25 if not blank else 1.45, (h - gap * (n - 1)) / n)
    tot = ih * n + gap * (n - 1)
    y = y + (h - tot) / 2
    size = min(fit(t, w - 0.7, ih, mx=24) for t in items)
    for i, t in enumerate(items):
        yy = y + i * (ih + gap)
        b = box(s, x, yy, w - 0.65, ih, fill='DCE6F8' if i % 2 == 0 else 'E8F0FE', line='3C78D8', adj=0.25)
        if blank:
            set_text(b, [(t, {'bold': True}), ('……………………………………………………', {'color': '7F7F7F', 'size': max(11, size - 6)})],
                     size=size, anchor='t')
        else:
            set_text(b, t, size=size)
        if numbered:
            o = box(s, x + w - 0.58, yy + ih / 2 - 0.26, 0.52, 0.52, fill='1F4E79', line=None, shape=MSO_SHAPE.OVAL)
            set_text(o, str(i + 1), size=16, color='FFFFFF', bold=True, align='c', autosize=False)


def cards(s, items, cols, x, y, w, h):
    n = len(items)
    rows = math.ceil(n / cols)
    gx, gy = 0.2, 0.2
    cw = (w - gx * (cols - 1)) / cols
    ch = min(2.6, (h - gy * (rows - 1)) / rows)
    tot = ch * rows + gy * (rows - 1)
    y = y + (h - tot) / 2
    has_body = any(b for _, b in items)
    hsize = min(fit(wd, cw, 0.6 if has_body else ch, mx=26 if has_body else 36) for wd, _ in items)
    bsize = min([fit(b, cw - 0.1, ch - 0.65, mx=20) for _, b in items if b] or [20])
    for i, (wd, body) in enumerate(items):
        r, c = divmod(i, cols)
        # RTL: first card on the right; centre last row
        in_row = min(cols, n - r * cols)
        offset = (cols - in_row) * (cw + gx) / 2
        xx = x + w - cw - c * (cw + gx) - offset
        yy = y + r * (ch + gy)
        if has_body:
            bd = box(s, xx, yy + 0.3, cw, ch - 0.3, fill='FFFFFF', line='6AA84F', adj=0.12)
            set_text(bd, body or ' ', size=bsize, anchor='m')
            bd.text_frame._txBody.find(qn('a:bodyPr')).set('tIns', str(Emu(Inches(0.38))))
            hd = box(s, xx + cw * 0.12, yy, cw * 0.76, 0.6, fill='6AA84F', line=None, adj=0.4)
            set_text(hd, wd, size=hsize, color='FFFFFF', bold=True, align='c')
        else:
            colrs = ['F6B26B', '93C47D', '6FA8DC', 'C27BA0', 'FFD966', '76A5AF']
            bd = box(s, xx, yy, cw, ch, fill=colrs[i % len(colrs)], line=None, adj=0.2)
            set_text(bd, wd, size=hsize, color='1F1F1F', bold=True, align='c')


def bubbles(s, items, x, y, w, h):
    n = len(items)
    rows = math.ceil(n / 2)
    bw = 4.3
    bh = (h - 0.25 * (rows - 1)) / rows
    size = min(fit(f'{a}: {t}', bw, bh - 0.1, mx=24) for a, t in items)
    for i, (who, txt) in enumerate(items):
        r = i // 2
        right = i % 2 == 0
        xx = x + w - bw if right else x + 0.15
        yy = y + r * (bh + 0.25)
        sh = box(s, xx, yy, bw, bh - 0.15, fill='CFE2F3' if right else 'D9EAD3', line='3C78D8' if right else '38761D',
                 shape=MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT)
        sh.adjustments[0] = -0.35 if right else 0.35
        sh.adjustments[1] = 0.62
        set_text(sh, [(who + ': ', {'bold': True, 'color': '1C4587' if right else '274E13'}), (txt, {})], size=size)
    s.shapes.add_picture(A('kids.png'), Inches(x + w / 2 - 1.15), Inches(y + h / 2 - 0.9), Inches(2.0), Inches(1.8))


def table(s, cols, nrows, x, y, w, h, first=None, firstcol=None):
    nr = nrows + 1
    rh = min(1.1, h / nr)
    gt = s.shapes.add_table(nr, len(cols), Inches(x), Inches(y), Inches(w), Inches(rh * nr))
    tbl = gt.table
    tblPr = tbl._tbl.tblPr
    tblPr.set('rtl', '1')
    for ci, cname in enumerate(cols):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = rgb('1F4E79')
        _cell_text(cell, cname, 18, 'FFFFFF', True)
    for ri in range(1, nr):
        tbl.rows[ri].height = Inches(rh)
        for ci in range(len(cols)):
            cell = tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb('F3F6FC' if ri % 2 else 'FFFFFF')
            t = ''
            if ri == 1 and first:
                t = first[ci]
            if firstcol and ci == 0 and ri - 1 < len(firstcol):
                t = firstcol[ri - 1]
            _cell_text(cell, t, 16, '1F1F5C', ci == 0 and bool(firstcol))
    tbl.rows[0].height = Inches(min(0.7, rh))
    return gt


def _cell_text(cell, t, size, color, bold):
    tf = cell.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p._p.get_or_add_pPr().set('rtl', '1')
    r = p.add_run()
    r.text = t
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = FONT
    r.font.color.rgb = rgb(color)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE


def note_bar(s, text, y=6.2, h=0.72):
    b = box(s, 2.4, y, 10.7, h, fill='D9EAD3', line='6AA84F', adj=0.25)
    set_text(b, text, size=fit(text, 10.7, h, mx=20), color='274E13', bold=True, align='c')


def build_slide(d, spec):
    ph = spec['phase']
    s = d.new(ph)
    if spec['type'] == 'exit':
        return exit_slide(s, spec)
    header(s, spec['chip'], spec.get('title'), ph)
    x, y, w, h = X0, Y0, X1 - X0, Y1 - Y0
    if spec.get('ai'):
        h -= 0.95
    if spec.get('note'):
        h -= 0.85
    t = spec['type']
    img = spec.get('img')
    if t == 'image':
        pic_fit(s, CROP(img), x + 0.2, y, w - 0.4, h, border='E69138')
    elif t in ('list', 'cards') and img:
        iw = 5.0
        pic_fit(s, CROP(img), x, y, iw, h, border='E69138')
        if t == 'list':
            items_list(s, spec['items'], x + iw + 0.25, y, w - iw - 0.25, h, blank=spec.get('blank', False))
        else:
            cards(s, spec['items'], min(spec.get('cols', 2), 2), x + iw + 0.25, y, w - iw - 0.25, h)
    elif t == 'list':
        items_list(s, spec['items'], x + 0.3, y, w - 0.3, h, blank=spec.get('blank', False))
    elif t == 'cards':
        cards(s, spec['items'], spec.get('cols', 3), x + 0.15, y, w - 0.15, h)
    elif t == 'bubbles':
        bubbles(s, spec['items'], x, y, w, h)
    elif t == 'table':
        table(s, spec['cols'], spec['rows'], x + 0.3, y + 0.1, w - 0.3, h - 0.1, spec.get('first'), spec.get('firstcol'))
    elif t == 'rule':
        rb = box(s, x + 0.3, y, w - 0.3, 1.35, fill='FFF2CC', line='BF9000', shape=MSO_SHAPE.ROUNDED_RECTANGLE, lw=2.5, adj=0.15)
        set_text(rb, spec['rule'], size=fit(spec['rule'], w - 0.3, 1.35, mx=24), color='7F6000', bold=True)
        items_list(s, spec['items'], x + 0.3, y + 1.55, w - 0.3, h - 1.55, blank=False)
    if spec.get('note'):
        note_bar(s, spec['note'], y=y + h + 0.12)
    if spec.get('ai'):
        ai_box(s, spec['ai'], y=Y1 - 0.85)
    return s


def exit_slide(s, spec):
    ov = box(s, 7.9, 0.15, 4.4, 1.3, fill='38761D', line=None, shape=MSO_SHAPE.OVAL)
    set_text(ov, 'تذكرة خروج', size=36, color='FFFFFF', bold=True, align='c', autosize=False)
    s.shapes.add_picture(A('thinker.png'), Inches(2.5), Inches(0.2), Inches(1.6), Inches(1.5))
    items = spec['items']
    link = spec.get('link')
    if not link:
        items_list(s, items, 2.6, 1.7, 10.5, 4.15, blank=True)
        wb = box(s, 4.5, 6.05, 7.0, 0.75, fill='FFFFFF', line='E69138', lw=2.25, adj=0.2)
        set_text(wb, EXIT_NOTE, size=18, color='7F7F7F', align='c')
        return s
    import qrcode, hashlib
    qp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qr', hashlib.md5(link.encode()).hexdigest()[:10] + '.png')
    os.makedirs(os.path.dirname(qp), exist_ok=True)
    if not os.path.exists(qp):
        qrcode.make(link, border=1, box_size=12).save(qp)
    items_list(s, items, 4.55, 1.7, 8.55, 4.15, blank=True)
    fr = box(s, 2.3, 1.75, 2.05, 2.55, fill='FFFFFF', line='E69138', lw=2.25, adj=0.08)
    s.shapes.add_picture(qp, Inches(2.42), Inches(1.85), Inches(1.8), Inches(1.8))
    cap = box(s, 2.3, 3.68, 2.05, 0.55, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE)
    set_text(cap, 'امسح الرمز ⬆', size=14, color='B45F06', bold=True, align='c')
    wb = box(s, 3.2, 6.05, 8.9, 0.75, fill='FFFFFF', line='E69138', lw=2.25, adj=0.2)
    short = link.replace('https://', '')
    set_text(wb, [('أجيب عن الأسئلة عبر Wordwall', {'rtl': True, 'bold': True}), (short, {'rtl': False})],
             size=15, color='1F4E79', align='c')
    return s


def objectives_slide(d, lesson, skill, deck):
    s = d.new('OBJECTIVES')
    lv = lesson['level'][1]
    bx, bw = 2.29, 9.6
    b1 = box(s, bx, 0.82, bw, 0.62, fill='B3C6E7', line=None, shape=MSO_SHAPE.RECTANGLE)
    set_text(b1, [(f'Arabic B- level {lv}', {'rtl': False, 'bold': True, 'align': 'l'}),
                  (f'Lesson Title: {lesson["title"]} - {SKILL_AR[skill]}', {'rtl': False, 'bold': True, 'align': 'l'})],
             size=15, color='000000', align='l', anchor='m')
    stds = STD[lesson['level']][skill]
    stext = [(('Standards: ' if i == 0 else '') + f'{c}  {t}', {'rtl': True, 'bold': True}) for i, (c, t) in enumerate(stds)]
    b2 = box(s, bx, 1.52, bw, 0.95, fill='B3C6E7', line=None, shape=MSO_SHAPE.RECTANGLE)
    set_text(b2, stext, size=fit('\n'.join(t for t, _ in stext), bw, 0.95, mx=16), color='000000')
    b3 = box(s, bx, 2.55, bw, 1.15, fill='B3C6E7', line=None, shape=MSO_SHAPE.RECTANGLE)
    set_text(b3, [('Learning Intentions (الأهداف)', {'rtl': False, 'align': 'l', 'bold': True}), ('• ' + deck['li'], {})],
             size=fit(deck['li'], bw, 0.8, mx=18), color='000000', anchor='t')
    sc = deck['sc']
    b4 = box(s, bx, 3.78, bw, 2.35, fill='B3C6E7', line=None, shape=MSO_SHAPE.RECTANGLE)
    lines = [('Success Criteria (معايير النجاح)', {'rtl': False, 'align': 'l', 'bold': True})]
    lines += [('✓ ' + t, {}) for t in sc]
    set_text(b4, lines, size=fit('\n'.join(sc), bw, 1.9, mx=19), color='000000', anchor='t')
    return s


def build_deck(lesson, skill):
    deck = lesson['decks'][skill]
    d = Deck()
    objectives_slide(d, lesson, skill, deck)
    for spec in deck['slides']:
        if spec['type'] == 'exit':
            spec = dict(spec, link=EXIT_LINKS.get((lesson['level'], lesson['week'], skill)))
        build_slide(d, spec)
    return d


# ---------------------------------------------------------------- lesson plans
def set_par(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r.text = ''


def set_cell(cell, lines):
    if isinstance(lines, str):
        lines = lines.split('\n')
    ps = cell.paragraphs
    while len(ps) < len(lines):
        new = copy.deepcopy(ps[-1]._p)
        ps[-1]._p.addnext(new)
        ps = cell.paragraphs
    n0 = len(cell.paragraphs)
    for p, t in zip(ps, lines):
        set_par(p, t)
    for p in ps[len(lines):]:
        p._p.getparent().remove(p._p)
    for i, p in enumerate(cell.paragraphs):
        fix_dir(p, strip=(i > 0))


AR = re.compile('[\u0600-\u06FF]')


def fix_dir(p, strip=True):
    pPr = p._p.get_or_add_pPr()
    num = pPr.find(qn('w:numPr'))
    if num is not None and strip:
        pPr.remove(num)
        ind = pPr.find(qn('w:ind'))
        if ind is not None:
            pPr.remove(ind)
    m = re.search('[A-Za-z\u0600-\u06FF]', p.text or '')
    if m and AR.match(m.group(0)):
        if pPr.find(qn('w:bidi')) is None:
            b = etree.SubElement(pPr, qn('w:bidi'))
        jc = pPr.find(qn('w:jc'))
        if jc is not None:
            pPr.remove(jc)
        # keep schema order: move bidi before jc/rPr-ish elements by re-inserting near start
        b = pPr.find(qn('w:bidi'))
        pPr.remove(b)
        order = ['w:pStyle', 'w:keepNext', 'w:keepLines', 'w:pageBreakBefore', 'w:framePr', 'w:widowControl', 'w:numPr',
                 'w:suppressLineNumbers', 'w:pBdr', 'w:shd', 'w:tabs', 'w:suppressAutoHyphens', 'w:kinsoku', 'w:wordWrap',
                 'w:overflowPunct', 'w:topLinePunct', 'w:autoSpaceDE', 'w:autoSpaceDN']
        idx = 0
        for i, ch in enumerate(list(pPr)):
            if ch.tag in [qn(o) for o in order]:
                idx = i + 1
        pPr.insert(idx, b)
    for r in p.runs:
        rPr = r._r.get_or_add_rPr()
        if strip:
            u = rPr.find(qn('w:u'))
            if u is not None:
                rPr.remove(u)
        if AR.search(r.text or '') and rPr.find(qn('w:rtl')) is None:
            rPr.append(etree.Element(qn('w:rtl')))


PH_ORDER = ['ENGAGE', 'EXPLORE', 'EXPLAIN', 'ELABORATE', 'EVALUATE']
OUT_TPL = {
 'ENGAGE': 'يشارك الطلاب في التأمل والتخمين، ويعبّرون عن معارفهم السابقة.',
 'EXPLORE': 'يبحث الطلاب ويستكشفون، ويدوّنون ملاحظاتهم بشكل فردي أو ثنائي.',
 'EXPLAIN': 'يتفاعل الطلاب ويجيبون (فكّر – زاوج – شارك)، ويستخدمون تقييم الأقران للتحقق من صحة عملهم.',
 'ELABORATE': 'تعمل كل مجموعة على المهمة المحددة ضمن الوقت المحدد، وتعرض ناتجها على الصف.',
 'EVALUATE': 'يكمل الطلاب تذكرة الخروج (ورقيًّا أو عبر Wordwall)، ويكتبون تقييمهم الذاتي.',
}
DIFF = {
 'vocab': ['مطابقة المفردة بمعناها أو بالصورة مع بنك كلمات.', 'توظيف المفردات في جمل من إنشائه.', 'كتابة فقرة قصيرة توظّف أربع مفردات جديدة على الأقل.'],
 'listen': ['الإجابة عن أسئلة اختيار من متعدد مع إعادة المقطع المسموع.', 'الإجابة عن أسئلة الفهم وتحديد الفكرة الرئيسة.', 'تلخيص النص المسموع وإبداء الرأي فيه مع التعليل.'],
 'read': ['قراءة فقرة قصيرة مع بطاقات مفردات مساندة والإجابة عن أسئلة مباشرة.', 'استخراج المعلومات المحددة من النص والإجابة عن أسئلة الفهم.', 'استنتاج الأفكار الضمنية وإبداء الرأي في النص.'],
 'write': ['إكمال إطار كتابة (جمل ناقصة) مع بنك كلمات.', 'كتابة النص وفق المخطط وشبكة التقييم.', 'كتابة نص موسّع مع توظيف أساليب لغوية إضافية.'],
}
SKILLS = {
 'vocab': ['التفكير النقدي', 'تعاون', 'تواصل', 'المهارات القائمة على المعايير:', '   يستدل على المعنى', '   يوظّف المفردات الجديدة'],
 'listen': ['التفكير النقدي', 'تعاون', 'تواصل', 'المهارات القائمة على المعايير:', '   يحدد النقاط الرئيسة', '   يطرح أسئلة ويجيب عنها'],
 'read': ['التفكير النقدي', 'تعاون', 'إبداع', 'المهارات القائمة على المعايير:', '   يحدد المعلومات', '   يستنتج ويُبدي رأيه'],
 'write': ['التفكير النقدي', 'إبداع', 'تواصل', 'المهارات القائمة على المعايير:', '   يخطط قبل الكتابة', '   يكتب وينقّح وينشر'],
}
RES = ['الكتاب المدرسي', 'العرض التقديمي (PPT)', 'السبورة الذكية', 'الماسح الضوئي QR / Wordwall', 'أوراق العمل – الدفتر – الأقلام']


def slide_desc(sp):
    out = []
    if sp['type'] == 'exit':
        out.append('تذكرة الخروج:')
        out += ['- ' + q for q in sp['items']]
        return out
    out.append(f'نشاط ({sp["chip"]}): {sp.get("title", "")}')
    if sp['type'] in ('list', 'rule'):
        if sp.get('rule'):
            out.append(sp['rule'])
        out += ['- ' + q for q in sp['items'][:5]]
    elif sp['type'] == 'cards':
        out.append('- ' + '، '.join(w for w, _ in sp['items']))
    elif sp['type'] == 'bubbles':
        out.append('- حوار ثنائي يوظّف المفردات الجديدة ويمثّله الطلاب.')
    elif sp['type'] == 'table':
        out.append('- جدول: ' + ' | '.join(sp['cols']))
    if sp.get('note'):
        out.append(sp['note'])
    if sp.get('ai'):
        out.append('تكنولوجيا: ' + sp['ai'])
    return out


def build_plan(lesson, skill, path):
    deck = lesson['decks'][skill]
    d = Document(PLAN_TPL)
    lv = lesson['level'][1]
    t0 = d.tables[0]
    set_cell(t0.cell(0, 1), f'Arabic B – Level {lv}')
    set_cell(t0.cell(0, 4), '')
    set_cell(t0.cell(0, 8), '')
    set_cell(t0.cell(0, 12), '')
    set_cell(t0.cell(1, 1), lesson['unit'])
    set_cell(t0.cell(1, 9), f'Arabic Unit {lesson["unit_no"]} Lesson {lesson["lesson_no"]}: {lesson["title"]} - {SKILL_AR[skill]}')
    stds = STD[lesson['level']][skill]
    sl = []
    for c, t in stds:
        sl += [c, t]
    set_cell(t0.cell(3, 0), sl)
    set_cell(t0.cell(3, 3), [deck['li']])
    sc = deck['sc']
    set_cell(t0.cell(3, 7), ['Almost all students will be able to', sc[0], 'Most students will be able to', sc[1],
                             'Some students will be able to', sc[2]])
    set_cell(t0.cell(3, 11), SKILLS[skill])
    set_cell(t0.cell(3, 13), RES)

    t1 = d.tables[1]
    by = {p: [] for p in PH_ORDER}
    for sp in deck['slides']:
        by[sp['phase']].append(sp)
    for i, ph in enumerate(PH_ORDER, start=1):
        desc = ['الوصف:']
        for sp in by[ph]:
            desc += slide_desc(sp)
        set_cell(t1.cell(i, 1), desc)
        set_cell(t1.cell(i, 4), ['المتوقع من الطلاب:', OUT_TPL[ph]])
    df = DIFF[skill]
    set_cell(t1.cell(7, 1), [df[0]])
    set_cell(t1.cell(7, 2), [df[1]])
    set_cell(t1.cell(7, 3), [df[2]])
    for ci in (4, 5, 6):
        set_cell(t1.cell(7, ci), ['Students:', '', '', ''])

    t2 = d.tables[2]
    set_cell(t2.cell(1, 0), [deck['cross']])
    set_cell(t2.cell(1, 1), [deck['uae']])
    set_cell(t2.cell(1, 2), ['الماسح الضوئي QR للاستماع، قاموس الترجمة الإلكتروني، Wordwall لتذكرة الخروج، أدوات الذكاء الاصطناعي بإشراف المعلم.'])
    set_cell(t2.cell(1, 3), [deck['real']])

    t3 = d.tables[3]
    set_cell(t3.cell(1, 1), ['أماكن جلوس تفضيلية، المساعدات البصرية – منظم الجرافيك والرسوم التوضيحية، بطاقات مفردات مصوّرة.'])
    set_cell(t3.cell(2, 1), ['مهمة الكتابة الموسعة (على أساس الاستقصاء)، ' + df[2]])
    set_cell(t3.cell(3, 1), ['قيادة المجموعات في أنشطة الهوية الوطنية، وربط الدرس ببيئة الإمارات.'])

    t4 = d.tables[4]
    for ri in (1, 2, 3):
        set_cell(t4.cell(ri, 1), [''])
        set_cell(t4.cell(ri, 2), [''])
    body = d.element.body
    for pm in body.iter(qn('w:pgMar')):
        if pm.get(qn('w:gutter')) is None:
            pm.set(qn('w:gutter'), '0')
    for sp in body.iter(qn('w:sdtPr')):
        tag = sp.find(qn('w:tag'))
        idel = sp.find(qn('w:id'))
        if tag is not None and idel is not None and list(sp).index(tag) > list(sp).index(idel):
            sp.remove(tag)
            idel.addprevious(tag)
    d.save(path)


def safe(s):
    return s.replace(' ', '-')


def main():
    os.makedirs(OUT, exist_ok=True)
    made = []
    for L in LESSONS:
        lvl = 'المستوى-' + L['level'][1]
        wk = f'الأسبوع-{L["week"]}'
        dd = os.path.join(OUT, wk, lvl)
        os.makedirs(os.path.join(dd, 'PPT'), exist_ok=True)
        os.makedirs(os.path.join(dd, 'Daily-Plans'), exist_ok=True)
        for skill in ('vocab', 'listen', 'read', 'write'):
            base = f'{SKILL_FILE[skill]}-{safe(L["title"])}'
            pp = os.path.join(dd, 'PPT', base + '.pptx')
            build_deck(L, skill).save(pp)
            dp = os.path.join(dd, 'Daily-Plans', 'خطة-' + base + '.docx')
            build_plan(L, skill, dp)
            made += [pp, dp]
    print('\n'.join(made))


if __name__ == '__main__':
    main()
