import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_az.csv'),dtype=str)
print(x.state.unique()[:10],x.county.unique()[:30]);print(x[x.NAME.str.contains('Pinal')].head(3).to_string(index=False)); print(x.GEOID.str.len().value_counts())