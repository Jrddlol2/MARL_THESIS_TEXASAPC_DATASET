"""All words on the poster (the figures hold their own labels). Result numbers are filled in from poster_numbers.json."""
import json, os
N = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '03_Figure_Redesigns', 'data', 'poster_numbers.json'), encoding='utf8'))
assert N['build'] == 'v3T', 'The wording below was written for v3T. Review every EH sentence before using another build.'
DROP = N['cut_difference_points']   # the wording below is only right if these hold
assert DROP['FH: ideal minus w250']['ci'][0] <= 0 <= DROP['FH: ideal minus w250']['ci'][1], 'Review "FH showed no clear drop".'
assert all(DROP[k]['ci'][0] > 0 for k in ('EH: ideal minus w250', 'FH: ideal minus B1', 'EH: ideal minus B1')), 'Review the claims that the cut fell.'
assert N['EH_vs_FH']['base']['p_holm'] > .05, 'Review "FH vs EH: no detectable CV difference".'
assert max(N['unfinished']['base'].values()) < 1.5, 'Review the unfinished-trips limit.'
c = lambda s, m, r: abs(N['change'][s][m][r]['change'])
P = lambda x: 'p < .001' if x < .001 else f'p = {x:.2f}'.replace('0.', '.')
TITLE = ['An Evaluation of Multi-Agent Reinforcement Learning', 'for Dynamic Bus Scheduling Under Non-Ideal Conditions']
SUBTITLE = 'Baseline benchmark and stress tests; MARL evaluation in progress'
AUTHORS = 'Khalil T. Badal  ·  Elijah David B. Lopez  ·  Jared Asher N. Mananguit  ·  Rence Joseph L. Marquez  ·  Jose Anton M. Medenilla'
AFFIL = 'Research Supervisor: Asst. Prof. Kanny Krizzy D. Serrano, MSc  |  Department of Electronics Engineering, University of Santo Tomas'
KEY = (f"On an ideal day in our test corridor, holding cut uneven bus gaps by about {c('base','cv','EH'):.0f} to {c('base','cv','FH'):.0f}%. "
       f"Average waiting barely changed, and bus trips took about {c('base','travel_s','EH'):.0f} to {c('base','travel_s','FH'):.0f}% longer.")
KEY_LABEL = 'Preliminary: rule-based baselines only. No final MARL evaluation yet. Uneven gaps are measured with headway CV.'
PROBLEM = 'A late bus finds more riders waiting, so it falls further behind. The bus behind it catches up.'
GAP = 'The studies we reviewed mostly test ordinary demand and traffic, not bad weather or breakdowns.'
OBJECTIVE = 'To evaluate a Multi-Agent Reinforcement Learning (MARL) controller for dynamic bus scheduling under baseline and non-ideal operating conditions.'
MAIN_H = 'On an ideal day, holding made gaps more even'
MAIN_C = (f"30 matched runs per rule; each thin line joins the same run. Large markers: averages. Bars: 95% intervals (some hidden by markers). "
          f"Headway CV = how uneven the gaps between buses are (0 = perfectly even). FH vs EH: no detectable CV difference ({P(N['EH_vs_FH']['base']['p_holm'])}).")
F4_H = 'Holding helped much less with one bus removed'
F4_C = 'Cut against No Control (NC, with its CV shown) in each case. Synthetic tests, 30 matched runs each. Bars: 95% intervals.'
F5_H = 'A long gap stays open after one bus is removed'
F5_C = 'One example run: No Control, no random variation. Planned gap: 10 min (20 min with one bus missing).'
MEANING = [
 ('Ideal day: ', 'both rules made the gaps more even, but bus trips took longer.'),
 ('25% slowdown (weather): ', f"EH’s cut in CV fell from {c('base','cv','EH'):.0f}% to {c('w250','cv','EH'):.0f}%. FH showed no clear drop (from {c('base','cv','FH'):.0f}% to {c('w250','cv','FH'):.0f}%)."),
 ('One bus removed: ', f"both cuts fell to about {c('B1','cv','FH'):.0f}%. Holding evens out gaps but cannot replace a bus."),
]
LIMITS = [
 ('', 'Synthetic tests; real routes may differ.'),
 ('', 'Riders who arrive while a bus is stopped can board without adding time.'),
 ('', 'Average waiting leaves out unfinished trips (ideal day: on average, about 1 or fewer).'),
]
MARL = 'Designed and prototyped. Next: finish training, then compare all four controllers on unseen test runs (planned January to April 2027).'
REFS = [
 '[1] C. F. Daganzo, Transp. Res. Part B, vol. 43, no. 10, pp. 913–921, 2009.',
 '[2] J. Rodriguez et al., Transp. Res. Part C, vol. 155, 104308, 2023.',
 '[3] P. A. Lopez et al., Proc. IEEE ITSC, pp. 2575–2582, 2018.',
]
BUILD_NOTE = f"All results: simulator build {N['build']}, 1 December 2026."
if __name__ == '__main__':
    t = [KEY, KEY_LABEL, PROBLEM, GAP, OBJECTIVE, MAIN_C, F4_C, F5_C, MARL] + [a + b for a, b in MEANING + LIMITS]
    print(sum(len(x.split()) for x in t), 'words (main text and captions; no title block, headings, figure labels or references)'); print('\n'.join(t))
