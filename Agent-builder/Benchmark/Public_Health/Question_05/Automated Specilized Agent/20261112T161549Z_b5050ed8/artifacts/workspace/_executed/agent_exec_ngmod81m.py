import json,os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'
s=json.loads(p.read_text())
s['completed_operations'] += ['adult-population-weighted descriptive sensitivity for overall SVI (separate population-weighted estimand)','audited missing sentinels and exact shared tract-FIPS support']
s['evidence']['verified_results']={'overall_index':{'complete_case_n':2221,'pearson_r':0.4661,'spearman_rho':0.4953,'q5_q1_asthma_difference_percentage_points':2.6648,'unweighted_ols_pp_per_0.1_rank':0.3302},'shared_key_coverage':'All 2,231 PLACES tract IDs uniquely match SVI IDs; SVI has 93 additional tract IDs. Among PLACES matched tracts 10 lack overall SVI and 10 lack themes 1, 2, 4; one lacks theme 3.','borough_r_values':{'Bronx':0.5951,'Kings':0.4072,'New York':0.7072,'Queens':0.0457,'Richmond':0.5499},'borough_fixed_effect_descriptive_slope_pp_per_0.1_rank':0.2229,'adult_population_weighted_overall_index_r':0.5003}
s['validation_gates'] += ['report pairwise usable n and sentinel missingness','distinguish equal-tract from adult-population-weighted estimand','qualify tract-FIPS agreement vs unverified boundary-vintage/time comparability','avoid causal and individual-level claims']
s['unresolved_assumptions'] += ['SVI high-rank direction and domain labels follow conventional field semantics but lack an included data dictionary; confirm against original source metadata before operational reuse','geographic contiguity/local spatial autocorrelation not evaluated']
s['next_action']='Deliver descriptive association results with missingness, FIPS-based geographic comparability evidence and limitations on temporal/boundary provenance and causal inference.'
p.write_text(json.dumps(s,indent=2))
print('updated',p)