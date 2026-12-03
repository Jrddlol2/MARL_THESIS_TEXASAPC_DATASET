"""Checks the exported conference poster PDF (and its PPTX) against the event's minimum contents and the verified numbers.
Run from anywhere: python qa_conference.py   -> prints PASS/FAIL per check and writes qa_report.txt beside this file."""
import os, sys, re, json, itertools
import pymupdf
from pptx import Presentation
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, '01_Content')); import conference_text as t
BASE = os.path.join(ROOT, '04_Final_Poster', 'B3_Conference_Poster_A1_Portrait_v3T')
N = json.load(open(os.path.join(ROOT, '02_Data_and_Figures', 'data', 'conference_numbers.json'), encoding='utf8'))
doc = pymupdf.open(BASE + '.pdf'); pg = doc[0]; MM = 72/25.4
txt = pg.get_text(); flat = ' '.join(txt.split())
spans = [s for b in pg.get_text('dict')['blocks'] if b['type'] == 0 for l in b['lines'] for s in l['spans'] if s['text'].strip()]
res = []
def check(name, ok, info=''): res.append((ok, name, info))
# page and margins
check('A1 portrait page (594 x 841 mm)', abs(pg.rect.width/MM - 594) < 1 and abs(pg.rect.height/MM - 841) < 1, f'{pg.rect.width/MM:.1f} x {pg.rect.height/MM:.1f} mm')
x0 = min(s['bbox'][0] for s in spans)/MM; x1 = max(s['bbox'][2] for s in spans)/MM; y0 = min(s['bbox'][1] for s in spans)/MM; y1 = max(s['bbox'][3] for s in spans)/MM
check('all text at least 15 mm from every edge', x0 >= 15 and y0 >= 15 and 594 - x1 >= 15 and 841 - y1 >= 15, f'left {x0:.1f}, top {y0:.1f}, right {594 - x1:.1f}, bottom {841 - y1:.1f} mm')
# fonts and images
fonts = pg.get_fonts(); check('every font embedded', all(f[1] != 'n/a' for f in fonts), ', '.join(sorted({f[3] for f in fonts})))
check('only Arial used for text', all('Arial' in f[3] for f in fonts), '')
imgs = pg.get_images(); check('raster images = the two logos only (charts are vector)', len(imgs) == 2, f'{len(imgs)} raster images')
sz = sorted({round(s['size']) for s in spans}); check('smallest text is 18 pt or more', sz[0] >= 18, f'sizes used: {sz}')
# required contents (event minimum)
for k in ['Abstract', 'Keywords:', 'Introduction', 'Thesis objective:', 'This stage:', 'Research question:', 'Methodology', 'Data and Results', 'Conclusion', 'References']:
    check(f'section present: {k}', k in flat)
check('thesis title present', ' '.join(t.TITLE) in flat)
for a in t.AUTHORS + [t.ADVISER]: check(f'name present: {a}', a in flat)
kw = re.search(r'Keywords:\s*(.*?)\s*Introduction', flat).group(1).split(', '); check('5 keywords or fewer', len(kw) <= 5, '; '.join(kw))
check('abstract 250 words or fewer', len(t.ABSTRACT.split()) <= 250, f'{len(t.ABSTRACT.split())} words')
# conclusion answers the research question (both parts)
check('conclusion answers both parts of the research question', 'Only partly.' in flat and '2. No.' in flat and 'regularity-only reward' in flat)
# references: 3 to 5, smaller than body text
refs = [s for s in spans if re.match(r'\[\d\]', s['text'].strip())]
ref_sz = {round(s['size']) for s in spans if any(s['text'] in r for r in t.REFS)}; body_sz = {round(s['size']) for s in spans if s['text'].strip() and s['text'].strip() in t.ABSTRACT}
check('3 to 5 references', 3 <= len(t.REFS) <= 5 and all(f'[{i}]' in flat for i in range(1, len(t.REFS) + 1)), f'{len(t.REFS)} references')
check('references set smaller than body text', max(ref_sz) < min(body_sz), f'references {sorted(ref_sz)} pt, abstract {sorted(body_sz)} pt')
figsrc = open(os.path.join(ROOT, '02_Data_and_Figures', 'make_conference_figures.py'), encoding='utf8').read()   # chart text is drawn as outlines, so read citations from the chart script
cited = set(re.findall(r' \[(\d)\]', flat.split('References')[0] + figsrc))   # a citation follows a space; code indexes like x[0] do not
check('every reference is cited, every citation has a reference', cited == {str(i) for i in range(1, len(t.REFS) + 1)}, 'cited: ' + ', '.join(sorted(cited)))
# numbers printed on the poster match conference_numbers.json (charts are drawn straight from the same files)
ID = N['ideal']; pc = lambda v: f'{v:+.1f}%'.replace('-', '−')
want = [f"{ID['cv']['mean']['NC']:.3f}", f"{ID['wait_s']['mean']['NC']:.1f}", f"{ID['travel_s']['mean']['NC']:,.0f}"]
for c in ('FH', 'EH'):
    want += [f"{ID['cv']['mean'][c]:.3f} ({pc(ID['cv'][c]['change'])})", f"{ID['wait_s']['mean'][c]:.1f} ({pc(ID['wait_s'][c]['change'])})", f"{ID['travel_s']['mean'][c]:,.0f} ({pc(ID['travel_s'][c]['change'])})"]
cut = lambda k: N['advantage'][k]['cut']; S = N['surge']; BD = N['breakdown']
want += [f"{round(cut('base EH'))} to {round(cut('base FH'))}%", f"{round(cut('severe EH'))} to {round(cut('moderate EH'))}%", f"{N['runs']:,}",
         f"{round(cut('w250 EH'))}%; FH’s stayed at {round(cut('w250 FH'))}%", f"p = {ID['EH_vs_FH_cv']['p']:.2f}".replace('0.', '.'),
         f"{min(x['lower'] for x in S)}–{max(x['lower'] for x in S)}", f"{round(100*min(x['share_unfinished'] for x in S))}–{round(100*max(x['share_unfinished'] for x in S))}%",
         f"up to {round(100*max(x['share_unfinished'] for x in S))}%", f"{BD['nc_first']/60:.1f} min", f"{BD['nc_last']/60:.1f} min", f"{BD['eh_last']/60:.1f} min"]
miss = [w for w in want if w not in flat]; check('all printed numbers match conference_numbers.json', not miss, f'{len(want)} numbers checked' + (f'; missing: {miss}' if miss else ''))
# no text blocks overlap
blk = [b['bbox'] for b in pg.get_text('dict')['blocks'] if b['type'] == 0]
ov = [(a, b) for a, b in itertools.combinations(blk, 2) if min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1]
check('no overlapping text blocks', not ov, f'{len(ov)} overlaps')
# PPTX: size and fonts
prs = Presentation(BASE + '.pptx')
check('PPTX slide is 594 x 841 mm, one slide', abs(prs.slide_width/36000 - 594) < .5 and abs(prs.slide_height/36000 - 841) < .5 and len(prs.slides) == 1)
names = set()
for sh in prs.slides[0].shapes:
    tfs = [sh.text_frame] if sh.has_text_frame else ([c.text_frame for r in sh.table.rows for c in r.cells] if sh.has_table else [])
    for tf in tfs:
        for p in tf.paragraphs:
            for r in p.runs: names.add(r.font.name)
check('PPTX text runs all Arial', names == {'Arial'}, str(names))
out = [f"{'PASS' if ok else 'FAIL'}  {n}" + (f'  ({i})' if i else '') for ok, n, i in res]
out.append(f'\n{sum(ok for ok, *_ in res)}/{len(res)} checks passed')
open(os.path.join(HERE, 'qa_report.txt'), 'w', encoding='utf8').write('\n'.join(out) + '\n'); print('\n'.join(out))
sys.exit(0 if all(ok for ok, *_ in res) else 1)
