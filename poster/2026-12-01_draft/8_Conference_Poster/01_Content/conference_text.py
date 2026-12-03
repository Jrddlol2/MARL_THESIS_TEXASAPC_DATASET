"""Words on the conference poster (A1 portrait). Sections follow the event's minimum contents, in order.
Result numbers are filled in from ../02_Data_and_Figures/data/conference_numbers.json (simulator build v3T).
The asserts stop the build if a claim in the words is no longer true for the numbers."""
import os, json
H = os.path.dirname(os.path.abspath(__file__))
N = json.load(open(os.path.join(H, '..', '02_Data_and_Figures', 'data', 'conference_numbers.json'), encoding='utf8'))
assert N['build'] == 'v3T' and N['runs'] == 1350
A, ADV, S, BD = N['ideal'], N['advantage'], N['surge'], N['breakdown']
cut = lambda k: ADV[k]['cut']
lo_hi = lambda ks: (min(cut(k) for k in ks), max(cut(k) for k in ks))
I_LO, I_HI = lo_hi(['base FH', 'base EH']); C_LO, C_HI = lo_hi(['moderate FH', 'moderate EH', 'severe FH', 'severe EH'])
TR_LO, TR_HI = sorted(A['travel_s'][c]['change'] for c in ('FH', 'EH'))
SH_LO, SH_HI = min(x['share_unfinished'] for x in S), max(x['share_unfinished'] for x in S)
LOW_LO, LOW_HI = min(x['lower'] for x in S), max(x['lower'] for x in S)
# claims below are only true if these hold
assert all(ADV[k]['p'] < .05 and ADV[k]['lo'] > 0 for k in ADV), 'every CV cut must be clearly above zero'
assert A['EH_vs_FH_cv']['p'] > .05 and all(abs(A['wait_s'][c]['change']) < 2 for c in ('FH', 'EH')), 'ideal-day claims'
assert all(x['p_holm'] < .05 and x['cv_surged'] < x['cv_no_surge'] for x in S), 'surge claim'
assert N['w250_EH_vs_FH_cv']['p'] < .05 and ADV['w250 EH']['hi'] < ADV['w250 FH']['lo'], '25% slowdown claim'
r = round
TITLE = ['An Evaluation of Multi-Agent Reinforcement Learning', 'for Dynamic Bus Scheduling Under Non-Ideal Conditions']
SUBTITLE = 'Rule-based baselines under non-ideal conditions: groundwork for the MARL evaluation'
UNIT = ['University of Santo Tomas', 'Faculty of Engineering', 'Department of Electronics Engineering']
AUTHORS = ['Khalil T. Badal', 'Elijah David B. Lopez', 'Jared Asher N. Mananguit', 'Rence Joseph L. Marquez', 'Jose Anton M. Medenilla']
ADVISER = 'Adviser: Asst. Prof. Kanny Krizzy D. Serrano, MSc'
ABSTRACT = (f"Bus holding is the standard fix for bus bunching, but it is usually tested only on ideal days. This thesis will evaluate a "
            f"multi-agent reinforcement learning (MARL) controller under non-ideal conditions; this stage builds the baselines it must beat. "
            f"In a 20-stop SUMO corridor, we compared No Control, Forward Headway and Even Headway holding under demand surges, "
            f"weather slowdown and bus breakdowns ({N['runs']:,} paired runs). Holding cut the headway coefficient of variation (CV) by "
            f"{r(I_LO)} to {r(I_HI)}% on an ideal day, but by only {r(C_LO)} to {r(C_HI)}% when all three disturbances acted together. "
            f"In surged runs, CV improved while up to {r(100*SH_HI)}% of rider trips went unfinished. Regularity alone is therefore not a "
            f"safe training objective: the MARL reward needs a served-demand term.")
KEYWORDS = ['bus bunching', 'holding control', 'headway regularity', 'microscopic traffic simulation', 'multi-agent reinforcement learning']
assert len(KEYWORDS) <= 5
INTRO = ("A late bus meets more waiting riders, dwells longer and falls further behind, while the bus behind it catches up. "
         "Holding, briefly delaying a bus at a stop to restore spacing, is the standard remedy [1], and MARL is being proposed "
         "to replace it [4]. Both are usually tested only on ideal days: steady demand, normal speeds and a full fleet.")
OBJECTIVES = [('Thesis objective: ', 'evaluate a MARL controller for dynamic bus scheduling under baseline and non-ideal conditions.'),
              ('This stage: ', 'build and stress-test the rule-based baselines it must beat, and check the measure it would be trained on.')]
QUESTION = 'Do rule-based holding baselines stay effective under non-ideal conditions, and is headway regularity a safe objective for training MARL?'
METHOD = "15 settings × 3 rules × 30 seeds = 1,350 runs. Measures: headway CV, waiting time, bus trip time, unfinished trips."
RA_H = 'A. Ideal day: holding evens out gaps, at a cost'
RA_T = (f"Brackets: change vs No Control. Both rules cut CV by {r(I_LO)}–{r(I_HI)}% and did not differ (p = {A['EH_vs_FH_cv']['p']:.2f}). "
        f"Waiting changed by 2% or less; trips took {r(TR_LO)}–{r(TR_HI)}% longer.").replace('0.', '.')
RB_H = 'B. Holding’s advantage shrinks under disturbance'
RB_T = (f"The CV cut fell from {r(I_LO)}–{r(I_HI)}% on an ideal day to {r(C_LO)}–{r(C_HI)}% with all three disturbances. "
        f"At 25% slowdown, EH’s cut fell to {r(cut('w250 EH'))}%; FH’s stayed at {r(cut('w250 FH'))}%.")
RC_H = 'C. During a surge, gaps look better while service fails'
RC_T = (f"Of the 15 surged runs per level, {LOW_LO}–{LOW_HI} had a lower CV than the same seeds without a surge, yet "
        f"{r(100*SH_LO)}–{r(100*SH_HI)}% of rider trips went unfinished. Likely cause: riders left behind by a full bus add no "
        f"boarding time (exploratory split).")
RD_H = 'D. A removed bus leaves a gap holding cannot close'
RD_T = (f"One clean run, bus removed at stop 6. The gap reached {BD['nc_first']/60:.1f} min after the breakdown and "
        f"{BD['nc_last']/60:.1f} min by the last stop. EH cut the final gap to {BD['eh_last']/60:.1f} min, limited by its 2-min hold cap.")
CONCLUSION = [('Only partly. ', f"Holding cut uneven gaps by {r(I_LO)} to {r(I_HI)}% on an ideal day but only {r(C_LO)} to {r(C_HI)}% under combined "
                                f"disturbances, and no hold can replace a missing bus."),
              ('No. ', 'Headway regularity improved while riders were left behind, so a regularity-only reward could teach MARL to accept failing service.')]
CONTRIB = ('Contribution: ', 'a tested set of non-ideal conditions and baselines for the MARL evaluation, and evidence that its reward needs a '
                             'served-demand term, as Zhao et al. use [5].')
NEXT = ('Next: ', 'train the MARL controller and compare it with these baselines under the same conditions (January to April 2027).')
LIMITS = 'Limits: synthetic straight corridor; disturbance levels are stress tests, not observed events. All results: simulator build v3T.'
REFS = ['[1] C. F. Daganzo, Transp. Res. Part B, vol. 43, no. 10, pp. 913–921, 2009.',
        '[2] J. Rodriguez et al., Transp. Res. Part C, vol. 155, 104308, 2023.',
        '[3] P. A. Lopez et al., Proc. IEEE ITSC, pp. 2575–2582, 2018.',
        '[4] J. Wang and L. Sun, Transp. Res. Part C, vol. 116, 102661, 2020.',
        '[5] Y. Zhao, D. A. Ramli and M. C. Lim, AI 2022, LNAI 13728, pp. 586–598, 2022.']
if __name__ == '__main__':
    words = ' '.join([' '.join(TITLE), SUBTITLE, ABSTRACT, ' '.join(KEYWORDS), INTRO, ' '.join(a + b for a, b in OBJECTIVES), QUESTION, METHOD,
                      RA_H, RA_T, RB_H, RB_T, RC_H, RC_T, RD_H, RD_T, ' '.join(a + b for a, b in CONCLUSION), ''.join(CONTRIB), ''.join(NEXT), LIMITS])
    print('words (without names and references):', len(words.split()), '| abstract:', len(ABSTRACT.split()))
    for x in (ABSTRACT, RA_T, RB_T, RC_T, RD_T, CONCLUSION[0][1]): print('-', x)
