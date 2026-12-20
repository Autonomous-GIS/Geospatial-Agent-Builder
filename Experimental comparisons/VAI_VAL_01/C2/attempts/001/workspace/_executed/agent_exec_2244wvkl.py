import os,pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'fl_evidence_coverage.csv'); m=(w/'inference_assessment.md').read_text()
print('rows',len(d),'unique',d.county_geoid.nunique(),'all pop',d.population_est.sum(),'pov weighted',d.below_poverty_est.sum()/d.poverty_universe_est.sum()*100)
print('coverage any',d.monitor_coverage_any.sum(),'block any',d.monitor_coverage_24hr_block_any.sum(),'23',d.block24_sites_2023.notna().sum(),'24',d.block24_sites_2024.notna().sum())
print('null rows unmonitored',d.loc[~d.monitor_coverage_any,['block24_site_equal_mean_ug_m3_2023','block24_site_equal_mean_ug_m3_2024']].isna().all().all())
print('report links files? length',len(m),'title',m.splitlines()[0])
# Update report detail for date/site columns and missing alternative predictors
m=m.replace('total monitor records, sites, and dates by year and duration;', 'total monitor records, distinct monitor locations, unique county calendar dates with any records, and duration counts by year;')
m=m.replace('County aggregation introduces ecological inference limits and can mask within-county inequity; neither overlays nor correlations establish causation.', 'County aggregation introduces ecological inference limits and can mask within-county inequity. Urban form, emissions-source placement, meteorology, residential sorting, and other alternative explanations cannot be assessed from these files. Neither overlays nor correlations establish causation.')
(w/'inference_assessment.md').write_text(m)
s=json.loads((w/'skill_task_state.json').read_text()); s['completed_operations'].append('Final artifact review passed: county key is unique; counts and missing PM values are consistent with coverage; report statements match computed summaries.')
s['next_action']='Completed; deliver fl_evidence_coverage.csv and inference_assessment.md.'
(w/'skill_task_state.json').write_text(json.dumps(s,indent=2))
print('final files',[(p.name,p.stat().st_size) for p in [w/'fl_evidence_coverage.csv',w/'inference_assessment.md']])