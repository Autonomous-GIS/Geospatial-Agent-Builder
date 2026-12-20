import pandas as pd, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(p/'acs_fl.csv',dtype=str)
print('shape',df.shape)
print('null counts',df.isna().sum().to_dict())
print('duplicate GEOID',df.GEOID.duplicated().sum(),'unique county codes',df.county.nunique(),'states',df.state.unique())
print('county examples',df[['county','NAME']].drop_duplicates().head(10).to_string(index=False))
md=df[df.county.astype(str).str.zfill(3)=='086']
print('matches Miami county by county==086',len(md));print(md.head(8).to_string(index=False));print('county vals selected',df[df.NAME.str.contains('Miami-Dade',na=False)][['county','NAME']].drop_duplicates().head().to_string(index=False))
print('header / tail');print(df.tail(3).to_string(index=False))
