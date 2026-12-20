import pandas as pd,os,re
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(D/'acs_az.csv',dtype=str)
# basic county selected based on county identifier or parsed GEOID / Name
sel=a[(a.county=='021') | a.GEOID.str.startswith('04021') | a.NAME.str.contains('Pinal County',case=False)]
print('selected union',len(sel));
# differences from component-generated GEOID
for nm, m in [('county021',a.county=='021'),('geoid county',a.GEOID.str.startswith('04021')),('name pinal',a.NAME.str.contains('Pinal County',case=False))]:print(nm,m.sum())
sel=sel.copy()
sel['build']='04'+sel['county'].str.zfill(3)+sel['tract'].str.zfill(6)
sel['geo_equals_components']=sel.GEOID==sel.build
print('key conflicts', (~sel.geo_equals_components).sum())
print(sel.loc[~sel.geo_equals_components,['NAME','state','county','tract','GEOID','build']].to_string(index=False))
# parsing NAME tract canonical
sel['name_tract']=sel.NAME.str.extract(r'Census Tract ([^;]+)')[0]
print('NAME unmatched/non format',sel.name_tract.isna().sum())
# compare displayed number normalized with tract to decimal conversion
# take tract six digit means last 2 decimals, leading tract integer
sel['tract_name_expected']=sel.tract.str[:-2].astype(int).astype(str)+'.'+sel.tract.str[-2:]
print('name disagreements', (sel.name_tract!=sel.tract_name_expected).sum())
print(sel.loc[sel.name_tract!=sel.tract_name_expected,['NAME','state','county','tract','GEOID','tract_name_expected']].to_string(index=False))
# get Pinal-ish samples extras
print('selected candidates non-county021')
print(sel[sel.county!='021'][['NAME','state','county','tract','GEOID','build']].to_string(index=False))