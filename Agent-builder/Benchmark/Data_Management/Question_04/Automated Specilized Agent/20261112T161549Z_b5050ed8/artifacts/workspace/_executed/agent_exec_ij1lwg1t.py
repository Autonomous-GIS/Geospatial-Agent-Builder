import os, pathlib, pandas as pd
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv'; d=pd.read_csv(p,dtype=str,keep_default_na=False)
xy=(d.latitude.str.strip()=='0')&(d.longitude.str.strip()=='0')
print('0,0 rows',xy.sum())
for label,mask in [('zero coords',xy),('valid coords',~xy)]:
 s=d[mask]
 print(label,'rows',len(s),'blank addr',s.address.str.strip().eq('').sum(),'blank facname',s.facname.str.strip().eq('').sum(),'zero BIN',s.bin.str.replace(',','',regex=False).eq('0').sum(),'zero BBL',s.bbl.str.replace(',','',regex=False).eq('0').sum(),'unique nonblank addresses',s.loc[s.address.str.strip()!='','address'].nunique())
print('zero coords no addr rows',int((xy & d.address.str.strip().eq('')).sum()))
print('unique combinations for unlocated no address',d[xy & d.address.str.strip().eq('')][['facname','facgroup','factype','datasource']].head(20).to_string(index=False))
# Count any records with no physical location evidence beyond name: no valid coord, no address, BIN zero, BBL zero
m=xy & d.address.str.strip().eq('') & d.bin.str.replace(',','',regex=False).eq('0') & d.bbl.str.replace(',','',regex=False).eq('0')
print('all weak evidence rows',m.sum())
# nonzero valid unique coordinate count
v=d.loc[~xy,'latitude'].str.strip()+'|'+d.loc[~xy,'longitude'].str.strip()
print('distinct valid coord pairs',v.nunique(),'rows at valid coords',len(v))
# count varied identity per identical coord, generic counts and examples of names addresses at 0,0
print('0 coord examples')
print(d[xy][['uid','facname','address','bin','bbl','datasource','geometry']].head(12).to_string(index=False))
