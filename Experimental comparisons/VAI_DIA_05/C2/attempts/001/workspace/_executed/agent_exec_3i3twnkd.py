import pandas as pd,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv');r=pd.read_csv(p)
print(r[r.analysis=='leave_one_site_out_equal_site'][['excluded_site','broward_equal_site_mean','miami_dade_equal_site_mean','equal_site_difference_miami_minus_broward']].to_string(index=False))
print(r[r.analysis=='primary_month'][['period','site_day_difference_miami_minus_broward']].to_string(index=False))
print(r[r.analysis=='input_audit'].notes.iloc[0])