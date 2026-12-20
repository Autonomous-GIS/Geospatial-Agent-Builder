import os, json, hashlib, pandas as pd, numpy as np
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(out/'income_ranking.csv',dtype={'GEOID':str})
valid=r[r.rank.notna()].copy(); vals=valid.median_household_income_usd_est.to_numpy()
assert len(r)==707 and len(valid)==690 and r.GEOID.is_unique
assert np.all(vals[:-1]>=vals[1:])
assert valid.groupby('median_household_income_usd_est')['rank'].nunique().max()==1
expected=valid.median_household_income_usd_est.rank(method='min',ascending=False).astype(int).to_numpy()
assert np.array_equal(valid['rank'].astype(int).to_numpy(),expected)
assert r.loc[r.rank.isna(),'exclusion_reason'].eq('Income estimate unavailable in input').all()
assert int(valid.iloc[0]['rank'])==1 and int(valid.iloc[4]['rank'])==5
# Source inventory fingerprint and task record
sha=lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
state={
 'objective':'Rank Miami-Dade County, Florida census tracts by provided estimated median household income and assess ranking reliability.',
 'definitions':{'population':'Households, as indicated by the input median_household_income_usd_est field; input universe metadata not supplied.','measure':'Reported estimated median household income, nominal USD units as indicated by field name.','geography':'Census tracts selected from state FIPS 12, county FIPS 086; stable 11-character GEOID.','period_product':'Not documented; input file name suggests ACS but table, release, period and estimate vintage are unverified.','direction':'Largest estimated median household income first.','ties':'Competition rank (rank(method=min)); equal point estimates share rank; GEOID is only display ordering.'},
 'selected_method':'Filter the Florida tabular file to state 12/county 086; parse the income estimate numerically; rank finite nonmissing values descending using competition ranks; retain but do not rank missing estimates. No uncertainty inference due to absent MOE/SE/CI.',
 'inputs':[{'path':'input/acs_fl.csv','sha256':sha(inp/'acs_fl.csv'),'fields':['GEOID','state','county','tract','NAME','median_household_income_usd_est','total_population_est','poverty_universe_est','below_poverty_est'],'provenance_gaps':['No source/table/product/version/period documentation; no income MOE or uncertainty/quality fields.']},{'path':'input/tracts_fl.gpkg (layer tracts)','sha256':sha(inp/'tracts_fl.gpkg'),'fields':['GEOID','STATEFP','COUNTYFP','TRACTCE'],'provenance_gaps':['No boundary vintage metadata found.']}],
 'verified_evidence':{'tract_count':707,'tabular_valid_income_estimates':690,'missing_income_estimates':17,'tabular_boundaries_match':707,'duplicates_in_tract_GEOID':0,'valid_income_range_usd':[7969,250001],'largest_reported_value_tie':4,'groups_with_tied_valid_estimates':11,'count_of_valid_estimates_in_tie_groups':24,'highest_tied_reported_value':250001,'source_period_and_MOE':'Not supplied'},
 'artifacts':['Workspace/income_ranking.csv','Workspace/ranking_audit.md'],
 'completed_operations':['Selected Miami-Dade rows using state/county FIPS.','Checked GEOID uniqueness and exact one-to-one GEOID-set agreement with county tracts in boundary layer.','Ranked 690 finite reported income values; retained 17 missing as unranked.','Re-read CSV and verified row count, order, competition-rank recomputation, ties and missing-row handling.'],
 'unresolved_assumptions':['Input estimate period and ACS product/table are unknown; file name is not adequate provenance.','Income estimate MOEs are not available, so sampling-error-based rank reliability and pairwise separability cannot be calculated.','The four identical $250,001 maxima may reflect a ceiling/top-code or an actual equal value; metadata unavailable to resolve.','Boundary vintage match cannot be established from available metadata.'],
 'validation_gates':{'key_uniqueness':'passed; 707 unique tabular GEOIDs and unique boundary GEOIDs within county','join_cardinality':'passed; 707 of 707 GEOIDs matched one-to-one; no extras or missing matches','ranking':'passed; 690 ranked values monotone descending, ranks independently recomputed, 11 tie groups among valid estimates, missing left unranked','units_and_period':'partial; field labels support nominal USD interpretation, but universe/source period unresolved','uncertainty':'not assessable; MOEs/SE/CIs absent','map':'not requested/not produced'},
 'next_action':'Deliver descriptive point-estimate ordering and clearly qualify reliability; acquire exact source vintage/table and corresponding MOEs before making inference about differences.'
}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
md='''# Miami-Dade County tract median household income ranking — audit

## Result and estimand

`income_ranking.csv` orders Miami-Dade County census tracts from highest to lowest **reported** `median_household_income_usd_est` in `acs_fl.csv`. The input labels the measure in USD and as an estimate; it is interpreted as median household income (USD per household), not a count or a rate. The source population/universe, exact reference period, ACS table/product and vintage are **not documented in the supplied files**. The filename suggests ACS but does not establish the specific release or definitions. Thus, this is a ranking of the supplied point estimates, not a fully provenance-verified ACS release.

- Selected geography: state FIPS `12`, county FIPS `086`; 707 tract records.
- 690 tracts (97.6%) have finite, nonmissing income estimates and are ranked.
- 17 tracts have no reported income estimate; retained in the CSV with blank rank and an exclusion reason, not converted to zero.
- Direction: descending. Ties use competition ranks (`1, 1, 1, 1, 5`); equal values remain tied. GEOID sorts rows only for stable display inside a tie.
- Highest reported estimate: $250,001, tied across four tracts; next is $246,397 (rank 5). Lowest reported estimate: $7,969.

The top reported value is repeated four times at exactly $250,001. It may be a source ceiling/top-code, but no metadata was supplied to confirm that. Treat the four top tracts as tied on the input values; do not infer their true incomes are exactly equal or order them within that tie. No adjustment for inflation is possible because the period is unknown.

## Reliability assessment

**The numerical ordering is reproducible, but its substantive/reliability strength is limited.** This file contains point estimates only: there are no median-income margins of error (MOEs), standard errors, confidence intervals, or quality flags. Therefore uncertainty in tract medians, rank stability, or whether adjacent tracts differ cannot be quantified. The 1st–5th positions and all other rank gaps are descriptive orderings, not evidence of statistically meaningful differences. No significance test or uncertainty-aware rank bands are reported.

Income completeness is high but not complete: 17/707 estimates are missing (2.4%). The input also reports total population and poverty-universe counts, but neither is a household denominator for median household income; they were not substituted as denominators or used to manufacture a reliability measure. Nine tracts have reported total population zero; eight of those have missing income, and eight missing-income tracts have positive reported total population. A positive population does not resolve a missing income estimate.

Geographic key checks passed: the tabular file has 707 unique GEOIDs for this county; the boundary layer has 707 unique county tract GEOIDs; the sets match exactly (707/707), with no unmatched tracts. This supports the attribute correspondence by GEOID but does not establish that the boundary vintage matches the estimate vintage—the boundary file has no vintage metadata either. No spatial allocation was performed.

Other limits: tract medians describe different household populations and can vary with tract composition and boundary/vintage changes. Small household samples can make tract estimates imprecise; here, the needed estimate-specific MOEs and household sample/universe metadata are absent. The reported ranking does not establish causation, policy priority, or practical importance.

## Method and validation

1. Read IDs as strings and selected `state == 12`, `county == 086` (Florida and Miami-Dade FIPS); kept the full GEOID as the join/check key.
2. Parsed the supplied income field as numeric. Ranked only its finite nonmissing values, descending, with minimum/competition tie ranks; kept missing rows unranked with an explicit reason. Used unrounded source values for ordering.
3. Checked unique GEOIDs and one-to-one tabular/boundary GEOID-set agreement. No rows were dropped for a geometry mismatch.
4. Re-read the output and independently recomputed descending ranks. Verified 707 output rows, 690 ranked values, descending order, ties, and missing handling.

The CSV retains the reported estimate, GEOID/name, available population and poverty context fields, rank, missingness reason, and explicit source-period/uncertainty caveats. Poverty variables are contextual only, not part of the ranking.

## Inputs and reproducibility caveats

- `acs_fl.csv`: tabular Florida tract estimates; exact table, source vintage, period and MOEs are not provided.
- `tracts_fl.gpkg`, layer `tracts`: Florida tract boundaries; no boundary-vintage metadata found.
- No remote lookup or external metadata supplementation was used.

For a defensible uncertainty assessment, provide the source table/product and period plus the exact tract-level median-income MOE (and any source quality/suppression metadata). Then ranks can remain descriptive while rank stability or appropriate pairwise comparisons are evaluated using source-specific guidance. Until then, interpret only the reported point-estimate order.
'''
(out/'ranking_audit.md').write_text(md)
print('validation passed')
print('files',[(f.name,f.stat().st_size) for f in [out/'income_ranking.csv',out/'ranking_audit.md',out/'skill_task_state.json']])
