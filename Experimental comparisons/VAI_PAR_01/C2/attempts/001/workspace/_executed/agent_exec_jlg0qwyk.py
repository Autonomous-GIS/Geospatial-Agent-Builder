import os, pandas as pd, numpy as np, json, math
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
s=df[(df.state=='42')&(df.county=='027')].copy()
# Inputs have no vintage/source/uncertainty columns; state explicitly rather than infer from geometry metadata.
N=s.below_poverty_est.sum(); Dt=s.total_population_est.sum(); Dp=s.poverty_universe_est.sum()
s['total_population_rate_pct']=100*s.below_poverty_est/s.total_population_est
s['poverty_universe_rate_pct']=100*s.below_poverty_est/s.poverty_universe_est.where(s.poverty_universe_est>0)
s['poverty_universe_share_of_total_pct']=100*s.poverty_universe_est/s.total_population_est
s['area_level']='Census tract'
s['source_period']='Not supplied'
s['source_geography_vintage']='Not supplied'
s['uncertainty_metadata']='Not supplied'
s['reporting_status']='Poverty-universe rate preferred if field definition is confirmed; uncertainty unavailable'
s.loc[s.poverty_universe_est.eq(0),'reporting_status']='Undefined: zero poverty-universe denominator; verify source'
s.loc[(s.poverty_universe_est>0)&(s.poverty_universe_est<100),'reporting_status']='Caution: denominator <100 (diagnostic only); verify source and uncertainty'
county={'area_level':'County aggregate','GEOID':'42027','NAME':'Centre County, Pennsylvania','below_poverty_est':N,'total_population_est':Dt,'poverty_universe_est':Dp,
 'total_population_rate_pct':100*N/Dt,'poverty_universe_rate_pct':100*N/Dp,'poverty_universe_share_of_total_pct':100*Dp/Dt,
 'source_period':'Not supplied','source_geography_vintage':'Not supplied','uncertainty_metadata':'Not supplied',
 'reporting_status':'Conditional pooled candidate: confirm poverty-universe definition and zero-universe tract; source metadata/uncertainty unavailable'}
cols=['area_level','GEOID','NAME','below_poverty_est','total_population_est','poverty_universe_est','total_population_rate_pct','poverty_universe_rate_pct','poverty_universe_share_of_total_pct','source_period','source_geography_vintage','uncertainty_metadata','reporting_status']
out=pd.concat([s[cols],pd.DataFrame([county])[cols]],ignore_index=True).sort_values(['area_level','GEOID'],kind='stable')
out.to_csv(w/'centre_poverty_estimates.csv',index=False,float_format='%.8f')
valid=s.poverty_universe_est>0
mean_p=float((100*s.below_poverty_est/s.total_population_est).mean())
mean_v=float((100*s.loc[valid,'below_poverty_est']/s.loc[valid,'poverty_universe_est']).mean())
small=s[(s.poverty_universe_est>0)&(s.poverty_universe_est<100)].set_index('GEOID')
zero=s[s.poverty_universe_est==0].iloc[0]
# Compose note with clearly conditional semantic interpretation.
note=f'''# Centre County poverty estimates: denominator comparison

## Decision

For a poverty **rate**, the standard denominator is the population for whom poverty status is determined. The input field `poverty_universe_est` appears intended to represent that population; **the file does not include source documentation that confirms the field definition**. Conditional on that interpretation, `below_poverty_est / poverty_universe_est × 100` is the suitable measure, rather than dividing by all residents. The latter is a distinct measure—estimated people below poverty as a share of total population—not the conventional poverty rate.

The denominator-based result is therefore the preferred candidate for a public-health report only after confirming the field definition and resolving the tract-level anomaly below. The point estimate alone is not publication-ready on the supplied evidence.

## Calculations

The input contains {len(s)} Centre County census-tract records. They have unique GEOIDs and match the {len(s)} Centre County GEOIDs in the supplied `tracts` layer one-to-one; the boundary layer was used only to check coverage, not to redistribute counts. The table's three count fields are nonnegative integer-valued estimates; the below-poverty estimate does not exceed either supplied denominator in any tract.

Summing the supplied tract estimates gives {int(N):,} below poverty, {int(Dp):,} in the purported poverty universe, and {int(Dt):,} total population.

- **Poverty-universe denominator:** {100*N/Dp:.2f}% ({int(N):,} / {int(Dp):,} × 100).
- **Total-population denominator:** {100*N/Dt:.2f}% ({int(N):,} / {int(Dt):,} × 100). Use only if the intended question is the share of all residents estimated below poverty.

These are pooled county ratios computed from summed counts, not means of tract percentages. For comparison, the unweighted tract means are {mean_v:.2f}% across the {int(valid.sum())} tracts with a positive poverty-universe denominator (the zero-denominator tract is undefined) and {mean_p:.2f}% using total population. Those means describe average tract rates, not a county population rate.

## Data-quality caveats

Tract **{zero.GEOID}** has a total-population estimate of {int(zero.total_population_est):,}, but `poverty_universe_est = 0` and `below_poverty_est = 0`. Its poverty-universe rate is undefined, not zero. The pooled ratio shown above includes the input values as supplied, so this row adds zero to both sums; it is conditional because the supplied files do not establish that this is a valid empty universe rather than missing or erroneous data. Verify it with the source before using the pooled estimate.

Two additional tracts have poverty-universe denominators below 100: **42027012100** ({int(small.loc['42027012100','poverty_universe_est']):,}; {int(small.loc['42027012100','below_poverty_est']):,} below poverty, yielding 100%) and **42027012200** ({int(small.loc['42027012200','poverty_universe_est']):,}; {int(small.loc['42027012200','below_poverty_est']):,} below poverty, yielding 0%). These are flagged for verification and cautious interpretation. The <100 flag is a simple diagnostic, not a universal suppression or reliability threshold.

## Scope and limitations

The supplied CSV labels these values as estimates but provides no source/agency, estimate period, poverty-threshold definition, source geography vintage, margin of error, confidence interval, or suppression/reliability metadata. The file's labels support a likely interpretation of the numerator and candidate denominator, but not independent verification of their semantics or comparability. Consequently, this is an arithmetic denominator comparison, not an independently source-validated or uncertainty-adjusted public-health estimate. The CSV explicitly marks period, vintage, and uncertainty as not supplied. Rates are percentages (scale 100) and are calculated from unrounded counts; a blank poverty-universe rate denotes a zero denominator. Area-level differences are descriptive and do not imply individual risk or causation.
'''
(w/'denominator_note.md').write_text(note)
# Validate artifact reload, keys, totals/rates, null behavior.
chk=pd.read_csv(w/'centre_poverty_estimates.csv',dtype={'GEOID':str})
tract=chk[chk.area_level=='Census tract']; c=chk[chk.area_level=='County aggregate']
assert len(tract)==41 and tract.GEOID.nunique()==41 and len(c)==1
assert (tract.below_poverty_est<=tract.poverty_universe_est).all()
assert tract.loc[tract.poverty_universe_est==0,'poverty_universe_rate_pct'].isna().all()
assert math.isclose(c.iloc[0].poverty_universe_rate_pct,100*N/Dp,abs_tol=1e-7)
assert math.isclose(c.iloc[0].total_population_rate_pct,100*N/Dt,abs_tol=1e-7)
print('revalidated',len(chk),'rows; county rates',c.iloc[0].poverty_universe_rate_pct,c.iloc[0].total_population_rate_pct,'undefined tract rates',tract.poverty_universe_rate_pct.isna().sum())
