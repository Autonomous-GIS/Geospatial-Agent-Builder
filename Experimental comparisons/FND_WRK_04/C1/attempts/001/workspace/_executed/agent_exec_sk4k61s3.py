import os,pandas as pd,numpy as np
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE']);base=Path(os.environ['AGENT_DATA_DIR']);regional=pd.read_csv(out/'regional_change.csv')
rows=[]
def put(cat,metric,value,units,scope,notes): rows.append(dict(category=cat,metric=metric,value=value,units=units,scope=scope,notes=notes))
# Main result rows
p=regional[regional.method.str.startswith('Primary')].set_index('state')
for st in ['Pennsylvania','Washington']:
 rr=p.loc[st]
 put('Primary estimate',f'{st} 2023 equal-monitor mean',rr.mean_2023_ug_m3,'µg/m³','2023','Daily 24-hour dataset; equal weight per monitor site; matched >=75%-coverage sites.')
 put('Primary estimate',f'{st} 2024 equal-monitor mean',rr.mean_2024_ug_m3,'µg/m³','2024','Same monitor sites as 2023.')
 put('Primary estimate',f'{st} change (2024 minus 2023)',rr.change_2024_minus_2023_ug_m3,'µg/m³','2023 to 2024','Negative value indicates lower recorded annual mean in 2024.')
 put('Primary estimate',f'{st} percent change',rr.percent_change,'% of 2023 mean','2023 to 2024','Percent computed from annual equal-monitor means.')
 put('Coverage',f'{st} paired monitors',int(rr.n_monitors_paired),'monitor sites','Both years','Only sites with >=75% of calendar days observed in each year.')
put('Comparison','PA minus WA difference in changes',p.loc['Pennsylvania'].change_2024_minus_2023_ug_m3-p.loc['Washington'].change_2024_minus_2023_ug_m3,'µg/m³','2023 to 2024','-1.606 means PA fell by about 1.606 µg/m³ more; signed change difference.')
put('Comparison','PA minus WA difference in decline magnitudes',abs(p.loc['Pennsylvania'].change_2024_minus_2023_ug_m3)-abs(p.loc['Washington'].change_2024_minus_2023_ug_m3),'µg/m³','2023 to 2024','Positive value means PA decline magnitude exceeded WA.')
put('Comparison','PA minus WA difference in percent changes',p.loc['Pennsylvania'].percent_change-p.loc['Washington'].percent_change,'percentage points','2023 to 2024','PA percent decline was about 9.95 percentage points larger.')
put('Uncertainty','Station bootstrap 2.5th percentile for PA-minus-WA change',-2.110252,'µg/m³','50,000 resamples','Percentile bootstrap resampling paired site-level annual changes separately within each state; monitoring-site variability only.')
put('Uncertainty','Station bootstrap 97.5th percentile for PA-minus-WA change',-1.085744,'µg/m³','50,000 resamples','Percentile bootstrap interval; does not include temporal/weather or measurement-system uncertainty.')
put('Uncertainty','Bootstrap fraction with PA-minus-WA change < 0',1.0,'fraction','50,000 resamples','Empirical resamples all indicated a larger PA decline; not a causal or population-level probability.')
# variation across valid estimator sensitivities
w=regional.pivot(index='method',columns='state',values='change_2024_minus_2023_ug_m3');dif=w.Pennsylvania-w.Washington
put('Robustness','Range of PA-minus-WA change differences across supplied sensitivities',f'{dif.min():.6f} to {dif.max():.6f}','µg/m³','8 sensitivity specifications','Every specification gives a more negative change in PA; see regional_change.csv for the state estimates.')
put('Robustness','Sensitivity specifications with PA larger decline',f'{int((dif<0).sum())}/{len(dif)}','specifications','All methods in regional_change.csv','Includes alternate completeness/network/duration/month/county-weighting treatments.')
# Data and design
D=pd.read_csv(base/'pm25_daily.csv');D['date']=pd.to_datetime(D.date_local,errors='coerce');D['year']=D.date.dt.year
for st,name in [(42,'Pennsylvania'),(53,'Washington')]:
 z=D[(D.state_fips==st)&D.year.isin([2023,2024])]
 put('Input coverage',f'{name} source rows',len(z),'rows','2023-2024','Rows before restricting duration family or matching monitor panel.')
 put('Input coverage',f'{name} negative source values',int((z.pm25_daily_mean<0).sum()),'rows','2023-2024','Retained for primary; sensitivity excludes negative source measurements. No source QA flags supplied in this table.')
 put('Input coverage',f'{name} station keys observed by year',f"2023: {z[z.year==2023][['county_fips','site_num']].drop_duplicates().shape[0]}; 2024: {z[z.year==2024][['county_fips','site_num']].drop_duplicates().shape[0]}",'county-site keys','2023 and 2024','Observed in source before 75% annual-coverage restriction.')
put('Input definition','Units','Micrograms/cubic meter (LC)','unit','Source file','All source rows use this unit string.')
put('Input definition','Sample durations','1 HOUR; 24-HR BLK AVG; 24 HOUR','duration classes','Source file','1-hour daily summaries and 24-hour summaries can represent overlapping observations; main analysis uses 24-hour records only.')
put('Analysis rule','Main completeness threshold',0.75,'fraction of calendar days','Per site and year','Require >=75% observed calendar days in both years for the paired primary panel; no interpolation.')
put('Spatial interpretation','Population weighting sensitivity','County means weighted by 2024 county population','method','Counties with eligible monitoring sites in both years','Does not estimate population exposure; a county monitor is not a county-wide concentration surface.')
support=pd.DataFrame(rows);support.to_csv(out/'comparison_support.csv',index=False)
print('support rows',len(support),'regional rows',len(regional));print('outputs',[(p.name,p.stat().st_size) for p in out.glob('*.csv')])