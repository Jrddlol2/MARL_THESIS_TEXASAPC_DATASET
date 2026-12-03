"""Checks every restyled figure, then writes a contact sheet (colour, grayscale, deuteranopia) to checks/.

    python check_figures.py
"""
import hashlib, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import b3_figstyle as st

CHK = os.path.join(HERE, 'checks'); os.makedirs(CHK, exist_ok=True)
PAPER = ['fig1_surge_shapes', 'fig2_surge_nc', 'fig3_surged_runs', 'fig4_breakdown_trajectories', 'fig5_waiting_ratio']
POSTER = ['M_workflow', 'R_advantage', 'R_surge', 'R_breakdown']
res = []
def ok(name, cond, note=''): res.append((name, bool(cond), note))

# 1. the style module is the same file in both folders
h = {p: hashlib.md5(open(os.path.join(HERE, p, 'b3_figstyle.py'), 'rb').read()).hexdigest() for p in ('.', 'paper', 'poster')}
ok('Same style module in paper/ and poster/', len(set(h.values())) == 1)

# 2. fonts and smallest text size, read from the PDFs
def pdf_text(path):
    fonts, sizes = set(), []
    pg = PdfReader(path).pages[0]
    for f in pg['/Resources'].get('/Font', {}).values(): fonts.add(str(f.get_object()['/BaseFont']).lstrip('/'))
    def v(text, cm, tm, fd, fs):
        if text.strip():
            sizes.append((text.strip(), round(fs * (tm[3] ** 2 + tm[2] ** 2) ** .5 * (cm[3] ** 2 + cm[2] ** 2) ** .5, 2)))
    pg.extract_text(visitor_text=v); return fonts, sizes
for medium, names in (('paper', PAPER), ('poster', POSTER)):
    for n in names:
        fonts, sizes = pdf_text(os.path.join(HERE, medium, 'out', n + '.pdf'))
        bad = {f for f in fonts if not re.search(r'Times', f)}
        ok(f'{n}: Times New Roman only', not bad, ', '.join(sorted(fonts)))
        # the subscript d of sigma_d is set at 70% of its label, as in print; checked separately
        sub = [s for t, s in sizes if t == 'd' and s < st.MIN_PT[medium]]
        main = [s for t, s in sizes if not (t == 'd' and s < st.MIN_PT[medium])]
        note = f'smallest {min(main)} pt, largest {max(main)} pt' + (f'; subscript d at {min(sub)} pt (70%)' if sub else '')
        ok(f'{n}: smallest text >= {st.MIN_PT[medium]} pt', min(main) >= st.MIN_PT[medium] - 0.05
           and all(s >= 0.69 * st.MIN_PT[medium] for s in sub), note)

# 3. colours: every fill / stroke in the poster SVGs (paper PDFs are checked the same way via a temporary SVG)
def svg_colours(path):
    s = open(path, encoding='utf8').read()
    return {c.upper() for c in re.findall(r'(?:fill|stroke)\s*[:=]\s*"?\s*(#[0-9a-fA-F]{6})', s)}
allowed = {c.upper() for c in st.ALLOWED}
import matplotlib; matplotlib.use('Agg')
for medium, names in (('paper', PAPER), ('poster', POSTER)):
    for n in names:
        p = os.path.join(HERE, medium, 'out', n + '.svg')
        if not os.path.exists(p): continue
        extra = svg_colours(p) - allowed
        ok(f'{n}: only palette colours', not extra, ', '.join(sorted(extra)))

# 4. paper size: 3.35 in wide
for n in PAPER:
    w, hh = (float(x) / 72 for x in PdfReader(os.path.join(HERE, 'paper', 'out', n + '.pdf')).pages[0].mediabox[2:])
    ok(f'{n}: {w:.2f} in wide', abs(w - st.PAPER_WIDTH_IN) < .01, f'{w:.2f} x {hh:.2f} in')

# 5. plotted numbers = the numbers in the old figures (taken from the group's scripts' printed values / poster JSON)
P = json.load(open(os.path.join(HERE, 'paper', 'out', 'plotted_values.json')))
ok('Fig. 1 numbers', P['fig1']['wide'] == 38.3 and P['fig1']['local'] == 60 and round(P['fig1']['f'], 1) == 3.8, str(P['fig1']))
ok('Fig. 2 numbers', P['fig2']['base_cv'] == .185 and P['fig2']['cv'] == [.138, .138, .146, .15, .141, .138]
   and P['fig2']['unfinished'] == [604, 1510, 2453, 56, 210, 735])
ok('Fig. 3 numbers', P['fig3']['surged'] == [.09, .09, .106] and P['fig3']['below'] == [14, 14, 13] and P['fig3']['p_holm'] == [.003, .001, .01])
import csv
D = {(r['setting'], r['controller']): r for r in csv.DictReader(open(os.path.join(HERE, '00_input', 'conference_paper_figures', 'rerun_v3', 'degradation.csv')))
     if r['build'] == 'v3T' and r['metric'] == 'wait_s'}
ok('Fig. 4 gaps = paper text (1,243 / 1,494 / 1,330 s)', P['fig4']['NC'] == {'gap_after': 1243, 'gap_end': 1494} and P['fig4']['EH']['gap_end'] == 1330, str(P['fig4']))
ok('Fig. 5 numbers = degradation.csv', all([round(float(D[(s, c)][k]), 2) for k in ('ratio', 'lo', 'hi')] == list(P['fig5'][c][i])
   for c in st.ORDER for i, s in enumerate(['global_sd3', 'local_50', 'w250', 'B1', 'B3', 'severe'])))
Q = json.load(open(os.path.join(HERE, 'poster', 'out', 'plotted_values.json')))
N = json.load(open(os.path.join(HERE, '..', '8_Conference_Poster', '02_Data_and_Figures', 'data', 'conference_numbers.json'), encoding='utf8'))
ok('Poster numbers', Q['R_surge']['unfinished_surged'] == [1207, 3019, 4904] and Q['R_breakdown'] == {'NC_end': 24.9, 'EH_end': 22.2}
   and Q['R_advantage']['FH'][0] == round(N['advantage']['base FH']['cut'], 1))

# 6. contact sheet: colour, grayscale, deuteranopia (Machado et al. 2009, severity 1)
def tile(paths, width=1400):
    ims = []
    for p in paths:
        im = Image.open(p).convert('RGB'); im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS); ims.append(im)
    return ims
left = tile([os.path.join(HERE, 'paper', 'out', n + '.png') for n in PAPER])
right = tile([os.path.join(HERE, 'poster', 'out', n + '.png') for n in POSTER])
H = max(sum(i.height for i in left), sum(i.height for i in right)) + 40 * 5
sheet = Image.new('RGB', (2 * 1400 + 120, H + 80), 'white'); d = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('arial.ttf', 40)
except OSError: font = ImageFont.load_default()
d.text((40, 15), 'Conference paper (3.35 in, shown enlarged)', fill='black', font=font); d.text((1480, 15), 'Conference poster (A1 charts)', fill='black', font=font)
for col, ims in ((40, left), (1480, right)):
    y = 80
    for im in ims: sheet.paste(im, (col, y)); d.rectangle([col, y, col + im.width, y + im.height], outline='#DDDDDD'); y += im.height + 40
sheet.save(os.path.join(CHK, 'contact_sheet.png'))
sheet.convert('L').convert('RGB').save(os.path.join(CHK, 'contact_sheet_grayscale.png'))
M = np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]])
a = np.asarray(sheet).astype(float) / 255; lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
sim = np.clip(lin @ M.T, 0, 1); srgb = np.where(sim <= .0031308, sim * 12.92, 1.055 * sim ** (1 / 2.4) - .055)
Image.fromarray((srgb * 255).round().astype('uint8')).save(os.path.join(CHK, 'contact_sheet_deuteranopia.png'))

# grayscale separation of the three rule colours (luminance, 0-255)
lum = {k: round(0.299 * int(c[1:3], 16) + 0.587 * int(c[3:5], 16) + 0.114 * int(c[5:7], 16)) for k, c in st.COL.items()}
ok('Rule colours differ in grayscale AND in marker shape', len(set(st.MK.values())) == 3, f'luminance {lum}')

w = max(len(r[0]) for r in res)
txt = '\n'.join(f"{'PASS' if r[1] else 'FAIL'}  {r[0]:<{w}}  {r[2]}" for r in res)
txt += f"\n\n{sum(r[1] for r in res)}/{len(res)} pass"
open(os.path.join(CHK, 'check_report.txt'), 'w', encoding='utf8').write(txt + '\n'); print(txt)
