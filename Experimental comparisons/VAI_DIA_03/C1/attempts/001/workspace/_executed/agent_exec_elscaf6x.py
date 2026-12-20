import os,subprocess,sys,pandas as pd
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[:1000])
df=pd.read_csv(os.path.join(W,'boundary_diagnosis.csv'))
print(df[df.metric.isin(['tract_count','county_area','tract_union_area','intersection_area','county_only_area','county_only_pct_county','county_covered_by_tracts_pct','tract_only_area','tract_only_pct_county','intersection_over_union','water_only_tract_outside_county','tract_invalid_geometry_count','tract_area_sum_minus_union'])].to_string(index=False))