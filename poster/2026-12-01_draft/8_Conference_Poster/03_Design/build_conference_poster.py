"""Builds the A1 portrait conference poster as one editable PowerPoint slide (sizes in mm).
Sections follow the event's minimum contents in order: title and names (with adviser), abstract with keywords,
introduction, methodology, data and results, conclusion, references.
Run ../02_Data_and_Figures/conference_data.py and make_conference_figures.py first."""
import os, sys
from PIL import Image, ImageFont
from lxml import etree
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, '01_Content')); import conference_text as t
EX = os.path.join(ROOT, '02_Data_and_Figures', 'exports'); OUT = os.path.join(ROOT, '04_Final_Poster', 'B3_Conference_Poster_A1_Portrait_v3T.pptx')
W, H, M, GAP, VG = 594, 841, 20, 15, 7; CW = W - 2*M; COLW = (CW - GAP)/2
NAVY, INK, MUTE, PALE, WHITE, BLUE = '1F3B63', '1F2933', '555B64', 'EAF0F8', 'FFFFFF', '0B63C5'
B, CAP, HD, SH, TP = 24, 22, 34, 26, 46                    # body, panel analysis, section heading, panel heading (pt)
def tw(s, pt, b): return ImageFont.truetype(r'C:\Windows\Fonts\arial' + ('bd' if b else '') + '.ttf', 2000).getlength(s)/2000*pt*25.4/72
def lines(runs, pt, w):
    n, x = 1, 0
    for s, b, *_ in runs:
        for word in s.split(' '):
            if not word: continue
            a = tw(word, pt, b); sp = tw(' ', pt, b)
            if x and x + sp + a > w - 1: n, x = n + 1, a
            else: x += (sp if x else 0) + a
    return n
LH = lambda pt: pt*1.195*25.4/72
def hgt(paras, pt, w, space=0): return sum(lines(r, pt, w)*LH(pt) for r in paras) + space*25.4/72*(len(paras) - 1)
prs = Presentation(); prs.slide_width, prs.slide_height = Mm(W), Mm(H)
for rel in prs.slide_master.part.rels.values():
    if rel.reltype.endswith('/theme'):
        x = etree.fromstring(rel.target_part.blob)
        for e in x.iter(qn('a:latin')):
            if e.getparent().tag in (qn('a:majorFont'), qn('a:minorFont')): e.set('typeface', 'Arial')
        rel.target_part._blob = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
lay = prs.slide_layouts[5]
for L in (prs.slide_master, lay):
    for p in list(L.placeholders):
        if p.placeholder_format.type in (13, 15, 16): p._element.getparent().remove(p._element)
s = prs.slides.add_slide(lay)
for p in list(s.placeholders):
    if p.placeholder_format.idx != 0: p._element.getparent().remove(p._element)
prs.core_properties.title = ' '.join(t.TITLE); prs.core_properties.author = 'Group B3'; prs.core_properties.subject = t.SUBTITLE
def fill_tf(tf, paras, pt, col=INK, space=0, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.line_spacing = 1.0; p.space_before = Pt(0); p.space_after = Pt(space if i < len(paras) - 1 else 0); p.alignment = align
        for s_, b, *c in runs:
            if not s_: continue
            r = p.add_run(); r.text = s_; r.font.size = Pt(pt); r.font.bold = b; r.font.name = 'Arial'; r.font.color.rgb = RGBColor.from_string(c[0] if c else col)
def text(x, y, w, paras, pt, name, space=0, **k):
    h = hgt(paras, pt, w, space); b = s.shapes.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h)); b.name = name; fill_tf(b.text_frame, paras, pt, space=space, **k); return h
def rect(x, y, w, h, col, name, line=None):
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Mm(x), Mm(y), Mm(w), Mm(h)); r.adjustments[0] = min(.5, 4/min(w, h)); r.fill.solid(); r.fill.fore_color.rgb = RGBColor.from_string(col)
    if line: r.line.color.rgb = RGBColor.from_string(line); r.line.width = Mm(.8)
    else: r.line.fill.background()
    r.shadow.inherit = False; r.name = name; return r
def figh(name, w): iw, ih = Image.open(os.path.join(EX, name + '.png')).size; return w*ih/iw
def picture(name, x, y, w, alt):
    png = os.path.join(EX, name + '.png'); h = figh(name, w); p = s.shapes.add_picture(png, Mm(x), Mm(y), Mm(w), Mm(h)); p.name = name; p._element.nvPicPr.cNvPr.set('descr', alt)
    part = Part(PackURI(f'/ppt/media/{name}.svg'), 'image/svg+xml', prs.part.package, open(os.path.join(EX, name + '.svg'), 'rb').read())
    rid = s.part.relate_to(part, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'); blip = p._element.find('.//' + qn('a:blip'))
    blip.append(etree.fromstring('<a:extLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}">'
        '<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        f'r:embed="{rid}"/></a:ext></a:extLst>'))
    return h
def heading(x, y, w, txt, name, pt=HD): return text(x, y, w, [[(txt, True)]], pt, name, col=NAVY) + 2.5
N = t.N; ID = N['ideal']
# ---------------- header: logos, unit, title, names, adviser ----------------
y = M - 2
for f, x, h, alt in (('UST_logo.jpg', M, 44, 'University of Santo Tomas seal'), ('ustenglogo.png', None, 42, 'UST Faculty of Engineering logo')):
    iw, ih = Image.open(os.path.join(HERE, f)).size; w_ = h*iw/ih; x = W - M - w_ if x is None else x
    p = s.shapes.add_picture(os.path.join(HERE, f), Mm(x), Mm(y + (44 - h)/2), Mm(w_), Mm(h)); p.name = f; p._element.nvPicPr.cNvPr.set('descr', alt)
y += text(M + 60, y + 1, CW - 120, [[('  ·  '.join(t.UNIT), False)]], 22, 'University unit', align=PP_ALIGN.CENTER) + 4
tt = s.shapes.title; th = hgt([[(x, True)] for x in t.TITLE], TP, CW); assert th < 2.1*LH(TP) and max(tw(x, TP, True) for x in t.TITLE) < CW - 2*50, 'title must fit in two lines'
tt.left, tt.top, tt.width, tt.height = Mm(M), Mm(y), Mm(CW), Mm(th); tt.name = 'Title'; fill_tf(tt.text_frame, [[(x, True)] for x in t.TITLE], TP, NAVY, align=PP_ALIGN.CENTER); y += th + 2
y += text(M, y, CW, [[(t.SUBTITLE, True)]], 28, 'Subtitle', col=BLUE, align=PP_ALIGN.CENTER) + 2.5
y += text(M, y, CW, [[('  ·  '.join(t.AUTHORS), False)], [(t.ADVISER, True)]], B, 'Proponents and adviser', align=PP_ALIGN.CENTER) + 6
# ---------------- abstract with keywords ----------------
AP = 10; ah = LH(HD) + 2.5 + hgt([[(t.ABSTRACT, False)]], B, CW - 2*AP) + 3 + hgt([[('Keywords: ', True), (', '.join(t.KEYWORDS), False)]], CAP, CW - 2*AP)
rect(M, y, CW, ah + 2*6, PALE, 'Abstract panel'); yy = y + 6
yy += heading(M + AP, yy, CW - 2*AP, 'Abstract', 'Abstract heading'); yy += text(M + AP, yy, CW - 2*AP, [[(t.ABSTRACT, False)]], B, 'Abstract') + 3
text(M + AP, yy, CW - 2*AP, [[('Keywords: ', True), (', '.join(t.KEYWORDS), False)]], CAP, 'Keywords'); y += ah + 12 + VG
# ---------------- introduction | methodology ----------------
x1, x2 = M, M + COLW + GAP; y0 = y
yl = y0 + heading(x1, y0, COLW, 'Introduction', 'Introduction heading')
yl += text(x1, yl, COLW, [[(t.INTRO, False)]], B, 'Introduction text') + 3
yl += text(x1, yl, COLW, [[(a, True), (b, False)] for a, b in t.OBJECTIVES], B, 'Objectives', space=6) + 4
qh = hgt([[('Research question: ', True, BLUE), (t.QUESTION, True)]], B, COLW - 16) + 12
rect(x1, yl, COLW, qh, WHITE, 'Research question box', line=BLUE); text(x1 + 8, yl + 6, COLW - 16, [[('Research question: ', True, BLUE), (t.QUESTION, True)]], B, 'Research question'); yl += qh
yr = y0 + heading(x2, y0, COLW, 'Methodology', 'Methodology heading')
yr += picture('M_workflow', x2, yr, COLW, 'Methodology: the same random start; a SUMO corridor with 20 stops and 10 buses; three rules (No Control, Forward Headway, Even Headway); three disturbances (demand surge, weather slowdown, breakdown), alone and combined; paired statistical tests.') + 3
yr += text(x2, yr, COLW, [[(t.METHOD, False)]], B, 'Methodology text')
y = max(yl, yr) + VG
print(f'header+abstract end {y0:.0f}, intro ends {yl:.0f}, methodology ends {yr:.0f}')
# ---------------- data and results: 2 x 2 panels ----------------
y += heading(M, y, CW, 'Data and Results', 'Results heading')
def panel_parts(hd, body, fig=None, tab_h=0): return [hgt([[(hd, True)]], SH, COLW) + 2, (figh(fig, COLW) if fig else tab_h) + 2, hgt([[(body, False)]], CAP, COLW)]
TAB_H = 4*20
P = [('A', t.RA_H, t.RA_T, None), ('B', t.RB_H, t.RB_T, 'R_advantage'), ('C', t.RC_H, t.RC_T, 'R_surge'), ('D', t.RD_H, t.RD_T, 'R_breakdown')]
ALT = {'R_advantage': 'Chart: cut in headway CV against No Control for FH and EH under six conditions, from about 45 to 47 percent on an ideal day down to 3 to 9 percent with all three disturbances.',
       'R_surge': 'Chart: in surged runs, headway CV falls from 0.183 to about 0.09 to 0.11 while unfinished trips per run rise to between about 1,200 and 4,900.',
       'R_breakdown': 'Chart: gap around the removed bus, stops 6 to 20. No Control grows from 20 to 24.9 minutes; Even Headway ends at 22.2 minutes.'}
parts = {k: panel_parts(hd, bd, fg, TAB_H) for k, hd, bd, fg in P}
for row in (('A', 'B'), ('C', 'D')):
    hh = max(parts[k][0] for k in row); fh = max(parts[k][1] for k in row)
    for k, x in zip(row, (x1, x2)):
        _, hd, bd, fg = next(p for p in P if p[0] == k)
        text(x, y, COLW, [[(hd, True)]], SH, f'Panel {k} heading', col=NAVY)
        if fg: picture(fg, x, y + hh, COLW, ALT[fg])
        else:
            tb = s.shapes.add_table(4, 4, Mm(x), Mm(y + hh + (fh - TAB_H)/2), Mm(COLW), Mm(TAB_H)).table; tb.first_row = True
            for j, w_ in enumerate((52, 70, 73.75, 73.75)): tb.columns[j].width = Mm(w_*COLW/269.5)
            pc = lambda v: f'{v:+.1f}%'.replace('-', '−')
            rows = [['Rule', 'Headway CV', 'Waiting, s', 'Trip time, s'], ['No Control', f"{ID['cv']['mean']['NC']:.3f}", f"{ID['wait_s']['mean']['NC']:.1f}", f"{ID['travel_s']['mean']['NC']:,.0f}"]]
            for c, nm in (('FH', 'Forward'), ('EH', 'Even')):
                rows.append([nm, f"{ID['cv']['mean'][c]:.3f} ({pc(ID['cv'][c]['change'])})", f"{ID['wait_s']['mean'][c]:.1f} ({pc(ID['wait_s'][c]['change'])})", f"{ID['travel_s']['mean'][c]:,.0f} ({pc(ID['travel_s'][c]['change'])})"])
            for i, r_ in enumerate(rows):
                tb.rows[i].height = Mm(TAB_H/4)
                for j, v in enumerate(r_):
                    cell = tb.cell(i, j); cell.margin_left = cell.margin_right = Mm(2); cell.margin_top = cell.margin_bottom = Mm(1); cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor.from_string(NAVY if i == 0 else (PALE if i % 2 == 0 else WHITE))
                    fill_tf(cell.text_frame, [[(v, i == 0 or j == 0)]], 22 if i == 0 else 24, WHITE if i == 0 else INK, align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            s.shapes[-1].name = 'Panel A table'
        text(x, y + hh + fh, COLW, [[(bd, False)]], CAP, f'Panel {k} analysis', col=MUTE)
    y += hh + fh + max(parts[k][2] for k in row) + VG
# ---------------- conclusion | references ----------------
CWL = CW*0.64; CWR = CW - CWL - GAP; y0 = y
yl = y0 + heading(M, y0, CWL, 'Conclusion', 'Conclusion heading')
CP = [[(f'{i}. ', True), (a, True), (b, False)] for i, (a, b) in enumerate(t.CONCLUSION, 1)] + [[(t.CONTRIB[0], True), (t.CONTRIB[1], False)], [(t.NEXT[0], True), (t.NEXT[1], False)]]
yl += text(M, yl, CWL, CP, B, 'Conclusion text', space=5)
xr = M + CWL + GAP; yr = y0 + heading(xr, y0, CWR, 'References', 'References heading')
yr += text(xr, yr, CWR, [[(r_, False)] for r_ in t.REFS], 18, 'References', space=3) + 4
yr += text(xr, yr, CWR, [[(t.LIMITS, False)]], 18, 'Limits and build', col=MUTE)
end = max(yl, yr); print(f'results end {y0:.0f}; conclusion ends {yl:.0f}, references end {yr:.0f}; page content must end by {H - M + 4:.0f} -> spare {H - M + 4 - end:.1f} mm')
assert end <= H - M + 4, 'Poster content runs past the bottom margin'
prs.save(OUT); print(OUT)
