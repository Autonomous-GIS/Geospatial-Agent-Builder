import os
w=os.environ['AGENT_WORKSPACE']
note='''# King County tract income–poverty association

Across King County, estimated median household income was strongly inversely associated with the estimated poverty rate (below-poverty population / poverty universe): Spearman’s ρ = −0.6428 (n = 493, two-sided p = 8.04 × 10⁻⁵⁹). The prespecified directional test for a negative association gives p = 4.02 × 10⁻⁵⁹.

Using tract internal-point latitude and the median latitude across all 495 King County tracts (47.5798212°), the association was similarly negative north of the median (latitude ≥ median: ρ = −0.6615, n = 248, two-sided p = 1.40 × 10⁻³²; negative-direction p = 6.98 × 10⁻³³) and south of it (latitude < median: ρ = −0.6562, n = 245, two-sided p = 1.50 × 10⁻³¹; negative-direction p = 7.51 × 10⁻³²). These results support the pattern that tracts with higher estimated household income tend to have lower estimated poverty rates in each grouping.

The analysis joined the Washington ACS table and tract geometries by GEOID, selected King County (county FIPS 033), and used pairwise complete cases. Of 495 tracts, 493 were analyzed: two had missing income estimates; one had a zero poverty-universe denominator (overlapping one of those two). The north/south split was based on all tract latitudes, with a tract exactly at the median assigned North. Tests are conventional Spearman rank correlations; p-values are unadjusted, two-sided values plus one-sided values for the negative alternative. These are descriptive tract-level associations, not causal effects or individual-level relationships, and may depend on estimates, geography, and aggregation.

Reproduce with `python analysis.py` (inputs from `AGENT_DATA_DIR`; outputs to `AGENT_WORKSPACE`).
'''
path=os.path.join(w,'decision_note.md')
open(path,'w').write(note)
print('word count',len(note.split()))
print('files',[(x,os.path.getsize(os.path.join(w,x))) for x in ['analysis.py','association_checks.csv','decision_note.md']])
print(open(os.path.join(w,'association_checks.csv')).read())
