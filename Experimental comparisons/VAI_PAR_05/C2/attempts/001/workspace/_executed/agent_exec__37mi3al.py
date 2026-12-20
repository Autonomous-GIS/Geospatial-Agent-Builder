import os,pandas as pd
from pathlib import Path
x=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'results.csv')
cols=['county_name','all_facility_records','all_open_records','all_closed_records','all_recorded_known_beds','open_recorded_known_beds','all_unknown_capacity_records','all_recorded_known_beds_per_1000','open_recorded_known_beds_per_1000','all_median_fill_beds_per_1000','open_median_fill_beds_per_1000']
print(x[x.all_closed_records.gt(0)][cols].to_string(index=False))
print('empty counties',x[x.all_facility_records.eq(0)].county_name.tolist())
print('county number unique positive unknown',x[['all_known_zero_records','all_positive_capacity_records','all_unknown_capacity_records']].sum().to_dict())
print('rates median/range',x.all_recorded_known_beds_per_1000.median(),x.all_recorded_known_beds_per_1000.min(),x.all_recorded_known_beds_per_1000.max())
print('csv cols',len(x.columns),list(x.columns))