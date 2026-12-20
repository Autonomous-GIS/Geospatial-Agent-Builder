import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'wa_pm25_year_comparison.csv'); d=pd.read_csv(p)
print(d.shape, d.row_type.value_counts().to_dict(), d.comparison_status.value_counts().to_dict())
print(d.tail(4).to_string(index=False))
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['wa_pm25_year_comparison.csv','recommendation.md']])