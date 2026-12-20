import os,pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'road_boundary_audit.csv')
df=pd.read_csv(p,dtype={'source_fid':'string','LINEARID':'string','county_geoid':'string','mapped_county_geoid':'string'},keep_default_na=False)
def fixgeo(s):
 if not s: return ''
 return '|'.join(str(int(float(x))) for x in s.split('|'))
df['mapped_county_geoid']=df.mapped_county_geoid.map(fixgeo)
df.to_csv(p,index=False,encoding='utf-8',float_format='%.6f')
# Ensure GEOID stays string, including required leading format
chk=pd.read_csv(p,dtype={'source_fid':str,'LINEARID':str,'county_geoid':str,'mapped_county_geoid':str},keep_default_na=False)
print(chk.loc[0,['source_fid','county_geoid','mapped_county_geoid','audit_class']].to_dict())
print('mapped values',chk.mapped_county_geoid.value_counts().head(8).to_dict())
assert chk.mapped_county_geoid.str.match(r'^(|\d{5}(\|\d{5})*)$').all()
assert len(chk)==66653 and chk.source_fid.nunique()==66653
print('validated',len(chk),'size',os.path.getsize(p))