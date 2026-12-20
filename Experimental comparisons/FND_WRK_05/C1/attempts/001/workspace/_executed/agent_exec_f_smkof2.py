import pandas as pd,os
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); print(h.state.value_counts(dropna=False).head(20).to_dict());print(h.county_fips.astype(str).head())