import pandas as pd,os
C=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'comparison_support.csv'))
print(C[C.analysis.str.contains('uncertainty')][['analysis','PA_change_ug_m3','WA_change_ug_m3','PA_minus_WA_signed_change_ug_m3','diagnostic']].to_string(index=False))