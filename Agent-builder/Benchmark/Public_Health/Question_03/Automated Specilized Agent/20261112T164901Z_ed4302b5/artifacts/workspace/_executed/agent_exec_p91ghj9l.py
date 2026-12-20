import os, pandas as pd, numpy as np, geopandas as gpd, json, re
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str})
p=p[p.countyname.isin(['Bronx','Kings','Queens'])].copy(); p['borough']=p.countyname.replace({'Kings':'Brooklyn'})
s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
cols=['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']
for c in cols: s[c]=pd.to_numeric(s[c],errors='coerce').mask(lambda z:z<0)
x=p.merge(s[['FIPS']+cols],left_on='tractfips',right_on='FIPS',how='left',validate='one_to_one')
x['asthma']=pd.to_numeric(x.casthma_crudeprev); x['adultpop']=pd.to_numeric(x.totalpop18plus)
# Extract interval widths from string
ci=x.casthma_crude95ci.str.extract(r'\(?\s*([\d.]+)\s*,\s*([\d.]+)\s*\)?').astype(float)
x['ci_lo']=ci[0]; x['ci_hi']=ci[1]; x['ci_width']=x.ci_hi-x.ci_lo
print('county-level summaries')
res=[]
for b,g in x.groupby('borough',sort=False):
 row={'borough':b,'n_tracts':len(g),'asthma_mean_unweighted':g.asthma.mean(),'asthma_median':g.asthma.median(),'asthma_min':g.asthma.min(),'asthma_max':g.asthma.max(),'asthma_wtd_adultpop':np.average(g.asthma,weights=g.adultpop),'ci_width_median':g.ci_width.median(),'svi_valid':g.RPL_THEMES.notna().sum(),'svi_median':g.RPL_THEMES.median()}
 row.update({f'{c}_median':g[c].median() for c in cols[1:]})
 rho=g[['asthma','RPL_THEMES']].corr(method='spearman').iloc[0,1]
 row['spearman_asthma_total_svi']=rho
 # quartile categories from borough-specific distributions among valid SVI
 z=g.dropna(subset=['RPL_THEMES']).copy(); q1=z.RPL_THEMES.quantile(.25); q3=z.RPL_THEMES.quantile(.75)
 row.update({'svi_q1':q1,'svi_q3':q3,'lowQ_asthma_mean':z.loc[z.RPL_THEMES<=q1,'asthma'].mean(),'highQ_asthma_mean':z.loc[z.RPL_THEMES>=q3,'asthma'].mean(),'highQ_n':int((z.RPL_THEMES>=q3).sum()),'high_asthma_and_high_svi':int(((z.asthma>=g.asthma.quantile(.75))&(g.RPL_THEMES>=q3)).sum())})
 res.append(row)
print(pd.DataFrame(res).round(3).to_string(index=False))
print('\nCorrelations themes')
for b,g in x.groupby('borough',sort=False):
 print(b, {c:round(g[['asthma',c]].corr(method='spearman').iloc[0,1],3) for c in cols})
print('\nall tract top quartile and SVI distributions')
for b,g in x.groupby('borough',sort=False):
 q=g.asthma.quantile(.75); hi=g[g.asthma>=q]; print(b,'cut',q,'topquartile mean',hi.asthma.mean(),'median totalSVI',hi.RPL_THEMES.median(),'valid SVI',hi.RPL_THEMES.notna().sum(),'n',len(hi),'maxid',g.loc[g.asthma.idxmax(),'tractfips'],'maxval',g.asthma.max())
# SVI unmatched and missing by borough in all full geometry rows
for b,f in [('Bronx','places_tracts_bronx.gpkg'),('Brooklyn','places_tracts_brooklyn.gpkg'),('Queens','places_tracts_queens.gpkg')]:
 geo=gpd.read_file(os.path.join(D,f)); print('geo',b,'rows',len(geo),'missing asthma',geo.casthma_crudeprev.isna().sum(),'plc source',len(p[p.borough==b]),'unique geoid',geo.GEOID.nunique())
# SVI missing extent in source and matched tracts
print('SVI null by column among PLACES',x[cols].isna().sum().to_dict())
print('SVI records unmatched to PLACES',len(set(s.FIPS)-set(p.tractfips)))
