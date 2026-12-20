import pandas as pd,os
r=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))
print(r[r.analysis.isin(['coverage','primary_24hr_block_average','leave_one_site_out','duration_sensitivity'])].to_string(index=False))