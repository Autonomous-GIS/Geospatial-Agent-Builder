import os, pandas as pd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(D/'acs_fl.csv',dtype={'state':str,'county':str,'tract':str,'GEOID':str})
mi=df[(df.state=='12')&(df.county=='086')].copy()
inc='median_household_income_usd_est'
v=mi.dropna(subset=[inc])
def weighted_median(values, weights):
    order=np.argsort(np.asarray(values)); vals=np.asarray(values)[order]; w=np.asarray(weights)[order]
    return float(vals[np.searchsorted(np.cumsum(w),w.sum()/2,side='left')])
valid_n=len(v); all_n=len(mi); pvalid=v.total_population_est.sum(); pall=mi.total_population_est.sum(); povvalid=v.poverty_universe_est.sum(); povall=mi.poverty_universe_est.sum()
rows=[
 {'approach':'County median household income (direct)','county_level_value':'','unit':'USD per household','tracts_used':0,'tracts_available':all_n,'coverage_basis':'Not available from provided tract median values','is_defensible_county_median':'No estimate obtainable from these inputs','interpretation':'No direct county-level median or household income distribution is supplied.','limitation':'A median is not additive. Tract medians (even with weights) do not reveal the pooled household income distribution or its 50th percentile.'},
 {'approach':'Median of tract median household income estimates','county_level_value':f'{v[inc].median():.2f}','unit':'USD per household (median across tracts)','tracts_used':valid_n,'tracts_available':all_n,'coverage_basis':f'{valid_n}/{all_n} tracts with nonmissing income medians','is_defensible_county_median':'No','interpretation':'Typical tract-level median; each tract contributes equally to the median of tract estimates.','limitation':'This is a median across geographic areas, not a median across Miami-Dade households; tract size and household distribution are ignored.'},
 {'approach':'Unweighted arithmetic mean of tract medians','county_level_value':f'{v[inc].mean():.2f}','unit':'USD per household (mean of tract medians)','tracts_used':valid_n,'tracts_available':all_n,'coverage_basis':f'{valid_n}/{all_n} tracts with nonmissing income medians','is_defensible_county_median':'No','interpretation':'Average of available tract median estimates.','limitation':'Not a county median or mean household income; gives a small tract equal influence to a large tract and averages medians rather than household incomes.'},
 {'approach':'Population-weighted mean of tract medians','county_level_value':f'{np.average(v[inc],weights=v.total_population_est):.2f}','unit':'USD per household (weighted mean of tract medians)','tracts_used':valid_n,'tracts_available':all_n,'coverage_basis':f'{pvalid:,.0f}/{pall:,.0f} total-population estimate across tracts ({pvalid/pall:.2%}); population is not households','is_defensible_county_median':'No','interpretation':'Descriptive proxy weighting tract medians by estimated total population.','limitation':'Population is not a household count; a weighted mean of tract medians is neither pooled median household income nor generally pooled mean income. 17 tract income values are missing.'},
 {'approach':'Poverty-universe-weighted mean of tract medians','county_level_value':f'{np.average(v[inc],weights=v.poverty_universe_est):.2f}','unit':'USD per household (weighted mean of tract medians)','tracts_used':valid_n,'tracts_available':all_n,'coverage_basis':f'{povvalid:,.0f}/{povall:,.0f} poverty-universe estimate across tracts ({povvalid/povall:.2%})','is_defensible_county_median':'No','interpretation':'Descriptive proxy weighting tract medians by estimated poverty-universe counts.','limitation':'Poverty universe is not the number of households and does not weight the household income distribution appropriately; weighted mean of medians is not a pooled median.'},
 {'approach':'Population-weighted median of tract medians','county_level_value':f'{weighted_median(v[inc],v.total_population_est):.2f}','unit':'USD per household (weighted median across tract estimates)','tracts_used':valid_n,'tracts_available':all_n,'coverage_basis':f'{pvalid:,.0f}/{pall:,.0f} total-population estimate across tracts ({pvalid/pall:.2%})','is_defensible_county_median':'No','interpretation':'Median of the tract median estimates using total population as weights.','limitation':'Still a median of tract summaries, not individual households; weights are population rather than household counts and within-tract distributions are unavailable.'},
 {'approach':'County poverty rate derived from tract counts (contextual, not income)','county_level_value':f'{mi.below_poverty_est.sum()/mi.poverty_universe_est.sum()*100:.4f}','unit':'Percent','tracts_used':all_n,'tracts_available':all_n,'coverage_basis':'All Miami-Dade tract rows; sums of below-poverty and poverty-universe estimates','is_defensible_county_median':'Not applicable (different measure)','interpretation':f"Sum below-poverty / sum poverty universe = {mi.below_poverty_est.sum():,.0f} / {mi.poverty_universe_est.sum():,.0f}.",'limitation':'This is a distinct county-level rate obtainable from additive numerator and denominator estimates; it is not a substitute for median household income.'}
]
out=pd.DataFrame(rows)
out.to_csv(W/'aggregation_comparison.csv',index=False)
note=f'''# Recovery note: Miami-Dade County median household income

## Finding

A defensible Miami-Dade County median household income **cannot be recovered from the supplied tract-level estimates alone**. The CSV has tract median household income estimates, not household-level incomes, tract income distributions, or a directly reported county estimate. Medians are not additive: aggregating tract medians—even with population or poverty-universe weights—does not produce the median of all households in the county. Do not report one of the proxy figures as the county median.

## What was checked

- Selected Florida (`state=12`), Miami-Dade (`county=086`) using the supplied geographic codes: **{all_n} tracts**.
- The supplied tract boundary layer contains **{all_n}** matching Miami-Dade GEOIDs, with a one-to-one match to the CSV selection.
- **{valid_n}** tract income median estimates are present; **{all_n-valid_n}** are missing. Available income values cover {pvalid:,.0f} of {pall:,.0f} summed tract population estimates ({pvalid/pall:.2%}); population coverage is only a diagnostic, not household coverage.
- No reference year, estimate uncertainty / margin of error, or income-distribution detail is present in the supplied CSV columns. This limits interpretation and reproducibility.

## County-level alternatives

`aggregation_comparison.csv` lists the computable alternatives and their limitations. Among the descriptive summaries of available tract medians, the median across tracts is **${v[inc].median():,.0f}**, the unweighted arithmetic mean is **${v[inc].mean():,.0f}**, and the total-population-weighted mean is **${np.average(v[inc],weights=v.total_population_est):,.0f}**. These describe tract-level estimates in different ways; none is the county household median. The poverty-universe-weighted mean and population-weighted median of tract medians are likewise proxies, not county medians.

A separate county-level indicator *is* derivable from additive tract counts: below-poverty estimates sum to **{mi.below_poverty_est.sum():,.0f}**, and the poverty-universe estimates sum to **{mi.poverty_universe_est.sum():,.0f}**, yielding an estimated county poverty rate of **{mi.below_poverty_est.sum()/mi.poverty_universe_est.sum()*100:.2f}%**. This is not an income statistic and must not be presented as a substitute.

## To obtain a defensible county median

Use a direct county-level median household income estimate for the intended reference period (and its margin of error), or obtain household-level income data / sufficiently detailed income distributions and pool them under appropriate survey weights. The tract median estimates alone cannot reconstruct the county median. The 17 missing tract income estimates also mean even the descriptive tract summaries cover less than all tracts.
'''
(W/'recovery_note.md').write_text(note,encoding='utf-8')
# quick validation
check=pd.read_csv(W/'aggregation_comparison.csv')
print('written',[(p.name,p.stat().st_size) for p in [W/'aggregation_comparison.csv',W/'recovery_note.md']])
print('rows',len(check),'no county median estimable',check.iloc[0]['county_level_value']=='','tracts',all_n,'valid',valid_n)
