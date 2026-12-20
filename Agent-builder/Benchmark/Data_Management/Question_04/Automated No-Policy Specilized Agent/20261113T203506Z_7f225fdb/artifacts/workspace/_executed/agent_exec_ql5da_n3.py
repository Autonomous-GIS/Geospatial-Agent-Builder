import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'facilities_brooklyn.csv');d=pd.read_csv(p); b=d.bin.astype(str).str.replace(',','',regex=False).str.strip(); d=d.assign(bin_s=b); nz=d[d.bin_s!='0']; f=nz.bin_s.value_counts()
print('nonzero bin freq distribution',f.value_counts().sort_index().to_dict())
print('nonzero bins with >1 row',int((f>1).sum()),'rows in multirecord nonzero bins',int(f[f>1].sum()))
# BIN multiple coords
cc=nz.groupby('bin_s').apply(lambda x:x[['latitude','longitude']].drop_duplicates().shape[0],include_groups=False)
print('nonzero BINs with >1 exact coord',int((cc>1).sum()), 'max coordinate variants',int(cc.max()))
print('zero BIN common co-loc grouping',d[d.bin_s=='0'].groupby(['latitude','longitude']).size().sort_values(ascending=False).head(5).to_dict())