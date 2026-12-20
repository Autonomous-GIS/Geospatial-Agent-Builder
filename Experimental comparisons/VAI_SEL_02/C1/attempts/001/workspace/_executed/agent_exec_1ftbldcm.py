import pandas as pd, os
w=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); w=w[(w.state_fips==53)].copy(); w['year']=pd.to_datetime(w.date_local).dt.year
print(w.groupby(['county_fips','site_num','poc','year']).size().unstack('year',fill_value=0).to_string())