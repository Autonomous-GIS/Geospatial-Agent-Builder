import pandas as pd, os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'road_attribute_audit.csv'); a=pd.read_csv(p)
print(a[(a.section=='quality_check')][['metric','count','percent','assessment','notes']].to_string(index=False))
print(a[(a.section=='value_counts') & (a.field.isin(['RTTYP','MTFCC','county_geoid']))][['field','value','count','percent']].to_string(index=False))
