import os, pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'acs_pa.csv',dtype={'GEOID':str})
sel=df[(df['state']==42)&(df['county']==27)].copy()
assert len(sel)==41 and sel['GEOID'].is_unique
num=int(sel['below_poverty_est'].sum()); poverty=int(sel['poverty_universe_est'].sum()); pop=int(sel['total_population_est'].sum())
assert num <= poverty <= pop
rows=[]
for method,denname,denom,selected,interp in [
 ('Poverty-status universe','poverty_universe_est (people with poverty status determined)',poverty,True,'Preferred: share of the population for whom poverty status is determined.'),
 ('Total-population denominator','total_population_est (all residents)',pop,False,'Not preferred: includes residents outside the poverty-status universe, diluting the poverty rate.')]:
 rows.append({'geography':'Centre County','state':'Pennsylvania','county_fips':'42027','tracts_aggregated':len(sel),'summary_method':method,'below_poverty_est':num,'denominator_variable':denname,'denominator_est':denom,'poverty_rate_pct':round(num/denom*100,2),'selected_for_public_health_report':selected,'interpretation':interp})
out=pd.DataFrame(rows)
csv=w/'centre_poverty_estimates.csv'; out.to_csv(csv,index=False)
rate1=num/poverty*100; rate2=num/pop*100; gap=rate1-rate2
note=f'''# Centre County poverty estimate: denominator note

## Recommendation
Use the **poverty-status-universe** summary for a public-health report: **{num:,} estimated people below poverty / {poverty:,} people in the poverty-status universe = {rate1:.2f}%**. This denominator matches the population for which poverty status is tabulated. Do not describe it as a percentage of every county resident.

The alternative calculation, dividing the same estimated count by total population (**{pop:,}**), is **{rate2:.2f}%**. It is not the appropriate poverty rate because total population includes residents for whom poverty status is not determined. It is lower by **{gap:.2f} percentage points** and should only be shown if explicitly labeled as a different, all-residents denominator.

## Method and checks
- Aggregated the 41 Centre County (FIPS 42027) tract records by summing the estimates; calculated the county rate as the sum of below-poverty estimates divided by the sum of the selected denominator. This is a ratio of summed counts, not an unweighted average of tract percentages.
- The tract inputs have an estimated total population of **{pop:,}**, a summed poverty-status universe of **{poverty:,}**, and **{num:,}** estimated people below poverty.
- One tract has total population 3,879 but a poverty-status universe and below-poverty estimate of 0. It contributes to the all-residents denominator but not the poverty-status denominator or numerator; retain this distinction rather than treating total population as the poverty universe.
- The state tract geometry file contains the same 41 Centre County GEOIDs as the estimate table. Geometry was used only as a coverage check; the county figures are sums of the supplied tract estimates.

## Reporting caveat
The supplied table does not identify an ACS vintage/period or provide margins of error. Before publication, add the applicable estimate period/source citation and uncertainty (for example, the ACS margin of error) if available. These are survey estimates, not exact counts.
'''
(w/'denominator_note.md').write_text(note)
print(out.to_string(index=False)); print('created',csv, (w/'denominator_note.md'), 'bytes',csv.stat().st_size,(w/'denominator_note.md').stat().st_size)
