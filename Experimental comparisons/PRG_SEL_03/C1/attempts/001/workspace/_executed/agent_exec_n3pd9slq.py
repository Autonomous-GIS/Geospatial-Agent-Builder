import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']; d=pd.read_csv(os.path.join(w,'results.csv'),dtype={'LINEARID':str,'state_code':str,'county_geoid':str,'intersected_county_geoid':str})
print(len(d),d.LINEARID.nunique(),(d.county_geoid!=d.intersected_county_geoid).sum(),d.within_county_length_m.min(),d.within_county_length_m.isna().sum(),d.within_county_length_m.sum(),d.county_geoid.str.len().value_counts().to_dict())
