import pandas as pd, os
base=os.environ['AGENT_DATA_DIR']
for f in ['asthma_summary_a.csv','asthma_summary_b.csv']:
 d=pd.read_csv(os.path.join(base,f))
 print(f, d.shape, d.columns.tolist(), '\n',d.head(12).to_string(index=False), '\nnull',d.isna().sum().to_dict(), 'dups',d.tractfips.duplicated().sum(), 'range',d.iloc[:,1].describe().to_dict())
places=pd.read_csv(os.path.join(base,'places_nyc_tracts.csv'))
print('\nplaces',places.shape, places.tractfips.nunique(),places.tractfips.dtype,places.totalpopulation.sum(),places.casthma_crudeprev.describe().to_dict())
