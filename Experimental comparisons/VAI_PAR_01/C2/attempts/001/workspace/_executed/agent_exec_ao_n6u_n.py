import os, json, math
from pathlib import Path
import pandas as pd
import geopandas as gpd
root=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(exist_ok=True,parents=True)
# Inspect/source subset keyed by explicit Pennsylvania and Centre County codes.
df=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
s=df[(df.state=='42')&(df.county=='027')].copy()
# Validation: identifiers and expected corresponding tract geometry
assert len(s)==41 and s.GEOID.is_unique
assert (s[['total_population_est','poverty_universe_est','below_poverty_est']].notna().all().all())
assert (s.total_population_est>0).all() and (s.poverty_universe_est>=0).all()
assert (s.below_poverty_est>=0).all() and (s.below_poverty_est<=s.poverty_universe_est).all()
g=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts')
ct=g[g.GEOID.astype(str).str.startswith('42027')]
assert ct.GEOID.is_unique and set(ct.GEOID.astype(str))==set(s.GEOID)
# Rates: counts are carried unrounded; zero denominators are undefined, not zero.
s['total_population_rate_pct']=100*s.below_poverty_est/s.total_population_est
s['poverty_universe_rate_pct']=100*s.below_poverty_est/s.poverty_universe_est.where(s.poverty_universe_est>0)
s['poverty_universe_share_of_total_pct']=100*s.poverty_universe_est/s.total_population_est
s['area_level']='Census tract'
s['reporting_status']='Preferred denominator rate; estimate uncertainty unavailable'
s.loc[s.poverty_universe_est.eq(0),'reporting_status']='Undefined: zero poverty-universe denominator; verify source'
s.loc[(s.poverty_universe_est>0)&(s.poverty_universe_est<100),'reporting_status']='Use poverty-universe denominator cautiously: denominator <100; verify source and uncertainty'
# Produce county row with pooled numerator/denominators, not mean of tracts.
N=float(s.below_poverty_est.sum()); Dt=float(s.total_population_est.sum()); Dp=float(s.poverty_universe_est.sum())
county={
 'GEOID':'42027','NAME':'Centre County, Pennsylvania','area_level':'County aggregate',
 'below_poverty_est':N,'total_population_est':Dt,'poverty_universe_est':Dp,
 'total_population_rate_pct':100*N/Dt,
 'poverty_universe_rate_pct':100*N/Dp if Dp>0 else float('nan'),
 'poverty_universe_share_of_total_pct':100*Dp/Dt,
 'reporting_status':'Conditional pooled estimate: verify zero-universe tract and source metadata/uncertainty before publication'
}
outcols=['area_level','GEOID','NAME','below_poverty_est','total_population_est','poverty_universe_est','total_population_rate_pct','poverty_universe_rate_pct','poverty_universe_share_of_total_pct','reporting_status']
out=pd.concat([s[outcols],pd.DataFrame([county])[outcols]],ignore_index=True)
out=out.sort_values(['area_level','GEOID'],kind='stable')
# preserve full computational precision in CSV; readable and reproducible
csvpath=w/'centre_poverty_estimates.csv'; out.to_csv(csvpath,index=False,float_format='%.8f')
# Cross-check pooled identities and selected independent calculations.
agg1=100*out.loc[out.area_level.eq('County aggregate'),'below_poverty_est'].iloc[0]/out.loc[out.area_level.eq('County aggregate'),'poverty_universe_est'].iloc[0]
agg2=100*s.below_poverty_est.sum()/s.poverty_universe_est.sum()
assert math.isclose(agg1,agg2,rel_tol=0,abs_tol=1e-12)
assert math.isclose(100*N/Dt,14.074639289678135,abs_tol=1e-10)
assert math.isclose(100*N/Dp,16.316609034484273,abs_tol=1e-10)
assert out.loc[(out.GEOID=='42027011202'),'poverty_universe_rate_pct'].isna().all()
# summary facts for note
z=s[s.poverty_universe_est.eq(0)]
small=s[(s.poverty_universe_est>0)&(s.poverty_universe_est<100)]
mean_pop=float((100*s.below_poverty_est/s.total_population_est).mean())
valid=s.poverty_universe_est>0
mean_univ=float((100*s.loc[valid,'below_poverty_est']/s.loc[valid,'poverty_universe_est']).mean())
note=f'''# Centre County poverty estimates: denominator decision

## Recommendation

For a poverty **rate** among people whose poverty status is determined, use `below_poverty_est / poverty_universe_est × 100`, not `below_poverty_est / total_population_est × 100`. The latter answers a different question (estimated people below poverty as a share of all residents) and dilutes the poverty rate with residents outside the poverty universe. Use the poverty-universe result in a public-health report only after resolving the data-quality caveat below and obtaining source year/vintage and uncertainty information. As delivered, the county result is a **conditional pooled candidate**, not publication-ready.

## Results and comparison

The input contains {len(s)} Centre County census-tract records, each with a unique GEOID. The tract boundaries contain the same {len(ct)} Centre County GEOIDs exactly once (EPSG:4326; no spatial redistribution was needed). Summing the supplied estimated counts gives {int(N):,} estimated people below poverty, {int(Dp):,} people in the poverty universe, and {int(Dt):,} total population.

- Pooled county estimate using poverty universe: **{100*N/Dp:.2f}%** (`{int(N):,} / {int(Dp):,} × 100`). This is the conceptually appropriate poverty-rate denominator.
- Pooled county estimate using total population: **{100*N/Dt:.2f}%** (`{int(N):,} / {int(Dt):,} × 100`). This is not the standard poverty rate; label it only as a share of total population below poverty if that alternative is intentionally wanted.
- The area-level unweighted means are {mean_univ:.2f}% across the {int(valid.sum())} tracts with positive poverty-universe denominators (undefined tract omitted) versus {mean_pop:.2f}% using total population. Neither is the county population rate; the CSV reports each tract's estimates and the pooled county row, not an unweighted mean as the aggregate.

## Material data-quality limitation

The poverty-universe estimate is zero for tract **42027011202**, although its total-population estimate is {int(z.total_population_est.iloc[0]):,}; its below-poverty estimate is also zero. Its tract poverty rate is therefore **undefined**, not zero. Two more tracts have unusually small reported poverty-universe denominators: **42027012100** ({int(small.iloc[0].poverty_universe_est):,}, with {int(small.iloc[0].below_poverty_est):,} below poverty) and **42027012200** ({int(small.iloc[1].poverty_universe_est):,}, with {int(small.iloc[1].below_poverty_est):,}). Those yield 100% and 0% point estimates, respectively, but are flagged for source verification and cautious interpretation; the <100 flag is a diagnostic, not a universal suppression/reliability rule.

The county calculation pools all provided counts, including the 0/0 tract, so that tract contributes nothing to either sum. Its result remains conditional: without source metadata, it is not possible to establish that the zero represents a valid empty poverty universe rather than missing/invalid data. Verify these tract records with the data provider before reporting the pooled estimate. Do not treat an undefined tract as a zero rate.

## Scope and limits

The supplied CSV labels fields as estimates but provides no estimate period, ACS/survey/source citation, geography vintage, poverty-threshold specification, margin of error, confidence interval, or suppression/reliability flags. Accordingly, this is a denominator comparison and arithmetic aggregation of supplied estimates—not an independently verified or uncertainty-adjusted public-health estimate. The CSV retains both alternative rates, all count denominators, and a per-area status. Rates are percentages (scale 100), calculated before rounding; blank poverty-universe rate denotes zero denominator. Tract-level variation is descriptive and does not imply individual risk or causation.
'''
(w/'denominator_note.md').write_text(note)
# inspect deliverable summary and status
print('written',csvpath, 'rows',len(out),'bytes',csvpath.stat().st_size)
print('county',out[out.area_level.eq('County aggregate')].to_dict('records'))
print('tract status counts',s.reporting_status.value_counts().to_dict())
print('selected check',out[out.GEOID.isin(['42027011202','42027012100','42027012200'])][['GEOID','below_poverty_est','poverty_universe_est','poverty_universe_rate_pct','reporting_status']].to_dict('records'))
print('note bytes',(w/'denominator_note.md').stat().st_size)
# factual task record
state={
 'objective':'Compare alternative denominators for estimated poverty in Centre County, PA; produce tract-level and pooled county CSV plus denominator rationale.',
 'definitions':{'numerator':'below_poverty_est; interpreted as estimated persons below poverty','candidate_denominators':{'total_population_est':'all estimated residents','poverty_universe_est':'estimated population for whom poverty status is determined'},'rate_scale':'percent (100)','target':'crude pooled county rate and tract rates; not unweighted mean'},
 'selected_method':'For each tract calculate 100*numerator/each denominator; zero denominator -> undefined. County candidate = 100*sum(numerator)/sum(denominator), not mean of tract rates.',
 'inputs':[{'path':'input/acs_pa.csv','fields':['state','county','GEOID','total_population_est','poverty_universe_est','below_poverty_est'],'observed_rows':len(df),'source_period_vintage_uncertainty':'not supplied in file metadata inspected'}, {'path':'input/tracts_pa.gpkg','layer':'tracts','crs':str(g.crs),'Centre_county_features':len(ct),'use':'GEOID coverage check only; no spatial allocation'}],
 'verified_evidence':{'Centre_tract_records':len(s),'unique_keys':bool(s.GEOID.is_unique),'matched_geometry_ids':True,'total_population_sum':int(Dt),'poverty_universe_sum':int(Dp),'below_poverty_sum':int(N),'pooled_poverty_universe_pct':100*N/Dp,'pooled_total_population_pct':100*N/Dt,'zero_poverty_universe_tracts':z.GEOID.tolist(),'positive_poverty_universe_below_100_tracts':small.GEOID.tolist()},
 'artifacts':['workspace/centre_poverty_estimates.csv','workspace/denominator_note.md'],
 'completed_operations':['Filtered state 42/county 027','Validated unique tract GEOIDs and exact one-to-one boundary GEOID coverage','Checked nonnegative counts, positive total population, numerator <= poverty universe','Computed tract rates and county pooled rates','Independently recomputed pooled ratios and tested zero-denominator output remains null'],
 'unresolved_assumptions':['No period, source agency/survey, vintage, uncertainty/MOE, or reliability/suppression metadata supplied','Meaning/validity of zero poverty-universe denominator in tract 42027011202 unresolved; verify before publication','Two sub-100 denominators flagged diagnostically, no source reliability rule available'],
 'validation_gates':{'key uniqueness and geometry coverage':'passed','numerator<=denominator and nonnegative counts':'passed','pooled rate recomputation':'passed','zero denominator remains undefined':'passed','source uncertainty and metadata verification':'unavailable; publication gate open'},
 'next_action':'Confirm anomalous tract and source vintage/uncertainty with provider before using the county point estimate in a public-health report.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
