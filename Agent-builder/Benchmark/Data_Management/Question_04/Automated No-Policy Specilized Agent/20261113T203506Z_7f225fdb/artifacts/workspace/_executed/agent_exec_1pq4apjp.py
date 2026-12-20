import pandas as pd,os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'facilities_brooklyn.csv'))
b=D.bin.astype(str).str.replace(',','',regex=False).str.strip(); bb=D.bbl.astype(str).str.replace(',','',regex=False).str.strip();z=D[b=='0']
print('zero BIN rows zero lat/lon',((z.latitude==0)&(z.longitude==0)).sum(),'coord groups',z[['latitude','longitude']].drop_duplicates().shape[0], 'nonzero coords groups',z[~((z.latitude==0)&(z.longitude==0))][['latitude','longitude']].drop_duplicates().shape[0])
print('zero BIN & zero BBL rows',( (b=='0') & (bb=='0')).sum(), 'zero BIN & missing address',z.address.isna().sum(), 'zero BIN with 0,0',((z.latitude==0)&(z.longitude==0)).sum())
print('nonzero BIN coordinate unique',D[b!='0'][['latitude','longitude']].drop_duplicates().shape[0])