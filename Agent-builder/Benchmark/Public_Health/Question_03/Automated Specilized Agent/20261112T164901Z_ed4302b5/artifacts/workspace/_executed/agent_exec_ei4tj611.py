import pandas as pd,os
p=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'places_nyc_tracts.csv'),dtype={'tractfips':str})
cols=[c for c in p if any(k in c for k in ['isolation','foodstamp','foodinsecu','housinsecu','shututility','lacktrpt','emotionspt'])]
print(cols); print(p[cols].notna().sum().to_dict()); print(p[cols].head().to_string(index=False))