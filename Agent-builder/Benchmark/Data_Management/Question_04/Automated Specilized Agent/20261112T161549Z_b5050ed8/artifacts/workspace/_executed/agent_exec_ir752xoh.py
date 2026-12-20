import os, pathlib, pandas as pd
src=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv'
out=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_unlocated_no_address.csv'
df=pd.read_csv(src,dtype=str,keep_default_na=False)
zero=df.latitude.str.strip().eq('0') & df.longitude.str.strip().eq('0')
no_addr=df.address.str.strip().eq('')
no_geom=df.geometry.str.strip().eq('')
nonzero_bin=df.bin.str.replace(',','',regex=False).ne('0')
nonzero_bbl=df.bbl.str.replace(',','',regex=False).ne('0')
assert len(df)==10030 and df.uid.nunique()==10030
assert (zero & no_geom).sum()==148
assert (zero & no_geom & no_addr).sum()==38
assert not (zero & no_geom & (nonzero_bin | nonzero_bbl)).any()
cols=['uid','facname','address','datasource','bin','bbl','latitude','longitude','geometry']
df.loc[zero & no_geom & no_addr,cols].to_csv(out,index=False)
print('checks pass; saved',out.name,'rows',len(pd.read_csv(out,dtype=str)))
print('distinct nonzero coordinate pairs', (df.loc[~zero,'latitude'].str.strip()+'|'+df.loc[~zero,'longitude'].str.strip()).nunique())
# Validate summary claims directly by reading files
for f in ['facility_inventory_a.csv','facility_inventory_b.csv']:
 print(f, pathlib.Path(os.environ['AGENT_DATA_DIR'],f).read_text().strip())
