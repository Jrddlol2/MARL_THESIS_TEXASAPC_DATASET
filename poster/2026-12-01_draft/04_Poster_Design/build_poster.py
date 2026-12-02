"""Builds the A1 landscape poster as one editable PowerPoint slide.
All text is editable. Figures go in as SVG (sharp at any size) with a PNG copy for older versions of PowerPoint.
Run ../03_Figure_Redesigns/poster_data.py and make_figures.py first. Sizes are in mm."""
import os, sys
from PIL import Image, ImageFont
from lxml import etree
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, '02_Poster_Content')); import poster_text as t
EX = os.path.join(ROOT, '03_Figure_Redesigns', 'exports'); OUT = os.path.join(ROOT, '05_Final_Poster', 'B3_Research_Poster_A1_DRAFT_v3T.pptx')
W, H, M, GAP = 841, 594, 20, 15; SIDE, MID = 218, 335
NAVY, INK, MUTE, PALE, WHITE = '1F3B63', '1F2933', '555B64', 'EAF0F8', 'FFFFFF'
LS = 1.0                                   # line spacing (PowerPoint sets Arial at about 1.19 x type size)
def tw(s, pt, b): return ImageFont.truetype(r'C:\Windows\Fonts\arial' + ('bd' if b else '') + '.ttf', 2000).getlength(s)/2000*pt*25.4/72
def lines(runs, pt, w):
    """Number of lines that (text, bold) runs need in a box w mm wide."""
    n, x = 1, 0
    for s, b in runs:
        for word in s.split(' '):
            if not word: continue
            a = tw(word, pt, b); sp = tw(' ', pt, b)
            if x and x + sp + a > w - 1: n, x = n + 1, a
            else: x += (sp if x else 0) + a
    return n
IND = 8                                    # bullet indent
def hgt(runs, pt, w): return lines(runs, pt, w)*pt*1.195*LS*25.4/72
prs = Presentation(); prs.slide_width, prs.slide_height = Mm(W), Mm(H)
for rel in prs.slide_master.part.rels.values():             # Arial as the theme font
    if rel.reltype.endswith('/theme'):
        x = etree.fromstring(rel.target_part.blob)
        for e in x.iter(qn('a:latin')):
            if e.getparent().tag in (qn('a:majorFont'), qn('a:minorFont')): e.set('typeface', 'Arial')
        rel.target_part._blob = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
lay = prs.slide_layouts[5]
for L in (prs.slide_master, lay):                            # drop the default date, footer and number boxes
    for p in list(L.placeholders):
        if p.placeholder_format.type in (13, 15, 16): p._element.getparent().remove(p._element)
s = prs.slides.add_slide(lay)
for p in list(s.placeholders):
    if p.placeholder_format.idx != 0: p._element.getparent().remove(p._element)
prs.core_properties.title = ' '.join(t.TITLE); prs.core_properties.author = 'Group B3'; prs.core_properties.subject = t.SUBTITLE
def fill_tf(tf, paras, pt, col=INK, space=0, anchor=MSO_ANCHOR.TOP, bullet=False):
    tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.line_spacing = LS; p.space_before = Pt(0); p.space_after = Pt(space if i < len(paras) - 1 else 0); p.alignment = 1
        if bullet:
            pr = p._p.get_or_add_pPr(); pr.set('marL', str(Mm(IND))); pr.set('indent', str(-Mm(IND))); e = etree.SubElement(pr, qn('a:buChar')); e.set('char', '•')
        for s_, b in runs:
            if not s_: continue
            r = p.add_run(); r.text = s_; r.font.size = Pt(pt); r.font.bold = b; r.font.name = 'Arial'; r.font.color.rgb = RGBColor.from_string(col)
def text(x, y, w, h, paras, pt, name, **k):
    b = s.shapes.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h)); b.name = name; fill_tf(b.text_frame, paras, pt, **k); return b
def rect(x, y, w, h, col, name):
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Mm(x), Mm(y), Mm(w), Mm(h)); r.adjustments[0] = min(.5, 4/min(w, h)); r.fill.solid(); r.fill.fore_color.rgb = RGBColor.from_string(col); r.line.fill.background(); r.shadow.inherit = False; r.name = name; return r
def picture(name, x, y, w, alt):
    png = os.path.join(EX, name + '.png'); iw, ih = Image.open(png).size; p = s.shapes.add_picture(png, Mm(x), Mm(y), Mm(w), Mm(w*ih/iw)); p.name = name
    p._element.nvPicPr.cNvPr.set('descr', alt)
    part = Part(PackURI(f'/ppt/media/{name}.svg'), 'image/svg+xml', prs.part.package, open(os.path.join(EX, name + '.svg'), 'rb').read())
    rid = s.part.relate_to(part, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'); blip = p._element.find('.//' + qn('a:blip'))
    blip.append(etree.fromstring('<a:extLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}">'
        '<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        f'r:embed="{rid}"/></a:ext></a:extLst>'))
    return w*ih/iw
def figh(name, w): iw, ih = Image.open(os.path.join(EX, name + '.png')).size; return w*ih/iw
# ---------- title block ----------
y = M - 2; LW = 102
tt = s.shapes.title; tt.left, tt.top, tt.width, tt.height = Mm(M), Mm(y), Mm(W - 2*M - LW), Mm(61); tt.name = 'Title'
fill_tf(tt.text_frame, [[(t.TITLE[0], True)], [(t.TITLE[1], True)]], 72, NAVY); y += 62
text(M, y, 690, 15, [[(t.SUBTITLE, True)]], 34, 'Subtitle', col='0B63C5'); y += 15.5
text(M, y, 690, 21.5, [[(t.AUTHORS, False)], [(t.AFFIL, False)]], 24, 'Authors', col=INK); y += 21 + 6
for f, x, h in (('UST_logo.jpg', W - M - 102, 60), ('ustenglogo.png', W - M - 41.6, 50)):
    iw, ih = Image.open(os.path.join(HERE, f)).size; p = s.shapes.add_picture(os.path.join(HERE, f), Mm(x), Mm(M - 2 + (60 - h)/2), height=Mm(h)); p.name = f
    p._element.nvPicPr.cNvPr.set('descr', {'UST_logo.jpg': 'University of Santo Tomas seal', 'ustenglogo.png': 'UST Faculty of Engineering logo'}[f])
# ---------- key finding ----------
kh = hgt([(t.KEY, True)], 48, W - 2*M - 24); bh = 6 + kh + 2.5 + 28*1.195*25.4/72 + 5
rect(M, y, W - 2*M, bh, NAVY, 'Key finding panel'); text(M + 12, y + 6, W - 2*M - 24, kh, [[(t.KEY, True)]], 48, 'Key finding', col=WHITE)
text(M + 12, y + 6 + kh + 2.5, W - 2*M - 24, 12, [[(t.KEY_LABEL, False)]], 28, 'Key finding label', col='FFD9A8'); y += bh + 11
TOP, BOT = y, H - M + 4
# ---------- columns: a list of sections, each a list of blocks ----------
def block_h(b, w):
    k = b[0]
    if k == 'h': return hgt([(b[1], True)], b[2], w) + 3
    if k == 'p': return hgt(b[1], b[2], w) + 3
    if k in 'lb': return sum(hgt(r, b[2], w - (IND if k == 'b' else 0)) for r in b[1]) + (len(b[1]) - 1)*b[3]*25.4/72 + 2
    if k == 'f': return figh(b[1], w) + 3
def draw(x, y, w, secs, label, bottom):
    need = sum(block_h(b, w) for sec in secs for b in sec); free = (bottom - y) - need; g = free/max(1, len(secs) - 1)
    print(f'{label}: needs {need:.0f} of {bottom - y:.0f} mm, gap between sections {g:.1f} mm')
    for i, sec in enumerate(secs):
        for j, b in enumerate(sec):
            h = block_h(b, w); nm = f'{label} {i + 1}.{j + 1}'
            if b[0] == 'h': text(x, y, w, h - 3, [[(b[1], True)]], b[2], nm + ' heading', col=NAVY)
            elif b[0] == 'p': text(x, y, w, h - 3, [b[1]], b[2], nm + ' text', col=b[3] if len(b) > 3 else INK)
            elif b[0] in 'lb': text(x, y, w, h - 2, b[1], b[2], nm + ' list', space=b[3], bullet=b[0] == 'b')
            elif b[0] == 'f': picture(b[1], x, y, w, b[2])
            y += h
        y += g
    return need
B, CAP = 28, 24
n = t.N; q = lambda s_, r: abs(n['change'][s_]['cv'][r]['change'])
x1, x2, x3 = M, M + SIDE + GAP, M + SIDE + GAP + MID + GAP
draw(x1, TOP, SIDE, [
 [('h', 'Why buses bunch', 38), ('f', 'F1_bunching', 'Drawing: three evenly spaced buses, then the same buses with two bunched together after a long gap.'), ('p', [(t.PROBLEM, False)], B)],
 [('h', 'Gap and objective', 38), ('p', [(t.GAP, False)], B), ('p', [('Objective: ', True), (t.OBJECTIVE, False)], B)],
 [('h', 'How we tested it', 38), ('f', 'F2_workflow', 'Method: the same random start, a SUMO simulation, three rules (No Control, Forward Headway, Even Headway), then paired tests.')],
], 'Left', BOT)
yb = TOP + block_h(('h', t.MAIN_H, 40), MID) + block_h(('f', 'F3_main_result'), MID) + block_h(('p', [(t.MAIN_C, False)], CAP), MID)
draw(x2, TOP, MID, [[('h', t.MAIN_H, 40), ('f', 'F3_main_result', f"Simulation results: ideal-day headway CV for 30 matched runs. Averages: No Control {n['cv_mean']['base']['NC']:.3f}, Forward Headway {n['cv_mean']['base']['FH']:.3f}, Even Headway {n['cv_mean']['base']['EH']:.3f}. A side panel shows changes in waiting and bus trip time."), ('p', [(t.MAIN_C, False)], CAP, MUTE)]], 'Middle top', yb)
w2 = (MID - GAP)/2
def h_sub(hd, fg, cp): return block_h(('h', hd, 32), w2) + block_h(('f', fg), w2) + block_h(('p', [(cp, False)], CAP), w2)
print('middle: top block ends', round(yb), 'sub blocks need', round(h_sub(t.F4_H, 'F4_stress_tests', t.F4_C)), round(h_sub(t.F5_H, 'F5_breakdown_example', t.F5_C)), 'space', round(BOT - yb))
ys = BOT - max(h_sub(t.F4_H, 'F4_stress_tests', t.F4_C), h_sub(t.F5_H, 'F5_breakdown_example', t.F5_C))
hh = max(block_h(('h', t.F4_H, 32), w2), block_h(('h', t.F5_H, 32), w2))
for x, hd, fg, cp, alt, nm in ((x2, t.F4_H, 'F4_stress_tests', t.F4_C, f"Simulation results: cut in headway CV against No Control. Ideal day: FH {q('base','FH'):.0f}%, EH {q('base','EH'):.0f}%. 25% slowdown: {q('w250','FH'):.0f}% and {q('w250','EH'):.0f}%. One bus removed: {q('B1','FH'):.0f}% and {q('B1','EH'):.0f}%.", 'Middle left'),
        (x2 + w2 + GAP, t.F5_H, 'F5_breakdown_example', t.F5_C, f"One example run: after a bus is removed at stop 6, the gap between the buses on either side is {n['example_gap_s']['6']/60:.1f} minutes at stop 7 and {n['example_gap_s']['19']/60:.1f} minutes at stop 20.", 'Middle right')):
    text(x, ys, w2, hh - 3, [[(hd, True)]], 32, nm + ' heading', col=NAVY); fh = picture(fg, x, ys + hh, w2, alt)
    text(x, ys + hh + fh + 3, w2, block_h(('p', [(cp, False)], CAP), w2) - 3, [[(cp, False)]], CAP, nm + ' caption', col=MUTE)
draw(x3, TOP, SIDE, [
 [('h', 'What it means', 38), ('l', [[(a, True), (b, False)] for a, b in t.MEANING], B, 8)],
 [('h', 'Limits', 38), ('b', [[(a + b, False)] for a, b in t.LIMITS], B, 4)],
 [('h', 'MARL: next step', 38), ('f', 'F6_marl_design', 'Planned MARL design, with no final results yet: each bus sees local information, one shared DDQN network is trained, and it chooses how long to hold and whether to skip a stop.'), ('p', [(t.MARL, False)], B)],
 [('l', [[(r, False)] for r in t.REFS + [t.BUILD_NOTE]], 18, 0)],
], 'Right', BOT)
prs.save(OUT); print(OUT)
