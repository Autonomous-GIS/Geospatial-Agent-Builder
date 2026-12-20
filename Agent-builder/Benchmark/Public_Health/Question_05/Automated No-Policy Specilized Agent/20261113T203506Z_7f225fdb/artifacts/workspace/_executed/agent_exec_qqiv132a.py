import pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str}); s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
only=sorted(set(s.FIPS)-set(p.tractfips)); print('SVI-only county prefixes/counts',pd.Series([x[:5] for x in only]).value_counts().to_dict()); print('examples',only[:15]);
m=p.merge(s,left_on='tractfips',right_on='FIPS')
print('matched missing SVI rows')
print(m[m.RPL_THEMES.isna()][['tractfips','countyname','casthma_crudeprev','RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']].to_string(index=False))
print('theme3 only sentinel rows')
print(m[(m.RPL_THEME3==-999)][['tractfips','countyname','casthma_crudeprev','RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']].head(20).to_string(index=False))
