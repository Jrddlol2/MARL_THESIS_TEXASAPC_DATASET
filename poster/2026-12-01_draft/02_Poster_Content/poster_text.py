"""All words on the poster (the figures hold their own labels). Result numbers are filled in from poster_numbers.json."""
import json, os
N = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '03_Figure_Redesigns', 'data', 'poster_numbers.json'), encoding='utf8'))
assert N['build'] == 'v3', 'The wording below was written for v3. Review every sentence before using another build.'
W25, DROP = N['change']['w250']['wait_s']['FH'], N['cut_difference_points']   # the wording below is only right if these hold
assert N['change']['base']['wait_s']['FH']['p'] > .05 and W25['p'] < .05 and W25['lo'] > 0, 'Review the waiting claims.'
assert max(N['unfinished'][s][r] for s in ('base', 'w250') for r in ('NC', 'FH')) < .1, 'Waiting leaves out unfinished trips: add that limit back.'
assert all(DROP[f'FH: ideal minus {s}']['ci'][0] > 0 for s in ('w250', 'B1')), 'Review the claims that the cut got smaller.'
c = lambda s, m, r: abs(N['change'][s][m][r]['change'])
P = lambda x: 'p < .001' if x < .001 else f'p = {x:.2f}'.replace('0.', '.')
TITLE = ['An Evaluation of Multi-Agent Reinforcement Learning', 'for Dynamic Bus Scheduling Under Non-Ideal Conditions']
SUBTITLE = 'Baseline benchmark and stress tests; MARL evaluation in progress'
AUTHORS = 'Khalil T. Badal  ·  Elijah David B. Lopez  ·  Jared Asher N. Mananguit  ·  Rence Joseph L. Marquez  ·  Jose Anton M. Medenilla'
AFFIL = 'Research Supervisor: Asst. Prof. Kanny Krizzy D. Serrano, MSc  |  Department of Electronics Engineering, University of Santo Tomas'
KEY = (f"On an ideal day in our test corridor, Forward Headway (FH) cut uneven bus gaps by about {c('base','cv','FH'):.0f}%. "
       f"Average waiting showed no clear change, but bus trips took about {c('base','travel_s','FH'):.0f}% longer.")
KEY_LABEL = 'Preliminary: rule-based baselines only. No final MARL evaluation yet. Uneven gaps are measured with headway CV.'
PROBLEM = 'A late bus finds more riders waiting, so it falls further behind. The bus behind it catches up.'
GAP = 'The studies we reviewed mostly test ordinary demand and traffic, not bad weather or breakdowns.'
OBJECTIVE = 'To evaluate a Multi-Agent Reinforcement Learning (MARL) controller for dynamic bus scheduling under baseline and non-ideal operating conditions.'
MAIN_H = 'On an ideal day, FH made gaps more even'
MAIN_C = (f"30 matched runs per rule; each thin line joins the same run. Large markers: averages. Bars: 95% intervals (some hidden by markers). "
          f"Headway CV = how uneven the gaps between buses are (0 = perfectly even). Waiting: no detectable change ({P(N['change']['base']['wait_s']['FH']['p'])}). "
          "Even Headway (EH) was also tested. Its results are left out because it directly uses an outdated travel-time table.")
F4_H = 'FH helped much less with one bus removed'
F4_C = 'FH’s cut against No Control (NC, CV shown). Synthetic tests, 30 matched runs each. Bars: 95% intervals.'
F5_H = 'A long gap stays open after one bus is removed'
F5_C = 'One example run: No Control, no random variation. Planned gap: 10 min (20 min with one bus missing).'
MEANING = [
 ('Ideal day: ', 'FH made the gaps more even, but bus trips took longer.'),
 ('25% slowdown (weather): ', f"FH’s CV cut fell to {c('w250','cv','FH'):.0f}%; waiting rose {W25['change']:.1f}% vs NC."),
 ('One bus removed: ', f"FH’s cut fell to about {c('B1','cv','FH'):.0f}%. Holding evens out gaps but cannot replace a bus."),
]
LIMITS = [
 ('', 'Synthetic tests; real routes may differ.'),
 ('', 'An outdated travel-time table sets rider arrivals. Results may change, especially at 25% slowdown.'),
 ('', 'Riders who arrive while a bus is stopped can board without adding time.'),
]
MARL = 'Designed and prototyped. Next: finish training, then compare MARL with NC, FH and EH on unseen test runs (planned January to April 2027).'
REFS = [
 '[1] C. F. Daganzo, Transp. Res. Part B, vol. 43, no. 10, pp. 913–921, 2009.',
 '[2] J. Rodriguez et al., Transp. Res. Part C, vol. 155, 104308, 2023.',
 '[3] P. A. Lopez et al., Proc. IEEE ITSC, pp. 2575–2582, 2018.',
]
BUILD_NOTE = f"All results: simulator build {N['build']}, 1 December 2026."
if __name__ == '__main__':
    t = [KEY, KEY_LABEL, PROBLEM, GAP, OBJECTIVE, MAIN_C, F4_C, F5_C, MARL] + [a + b for a, b in MEANING + LIMITS]
    print(sum(len(x.split()) for x in t), 'words (main text and captions; no title block, headings, figure labels or references)'); print('\n'.join(t))
