import os,pandas as pd,json,re
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; a=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
# parse Census tract label and compare to geoid tract component numerically, rounded to 2 decimals
m=a.NAME.str.extract(r'^Census Tract ([0-9]+(?:\.[0-9]+)?); (.+) County; Florida$',expand=True)
label=pd.to_numeric(m[0],errors='coerce'); code=pd.to_numeric(a.tract,errors='coerce')/100
bad=int((label.round(2)!=code.round(2)).sum()+label.isna().sum())
county_names=pd.DataFrame({'county':a.county,'county_name':m[1]})
name_consistency=int((county_names.groupby('county').county_name.nunique()>1).sum())
path=os.path.join(W,'audit_summary.json'); s=json.load(open(path))
s['geographic_match']['acs_name_to_geoid_tract_mismatch_rows']=bad
s['geographic_match']['acs_county_name_inconsistent_within_county_code_count']=name_consistency
with open(path,'w') as f: json.dump(s,f,indent=2,allow_nan=False)
print('name tract mismatch',bad,'inconsistent county-name codes',name_consistency)