import os,pandas as pd
W=os.environ['AGENT_WORKSPACE']
print(open(W+'/recommendation.md').read())
d=pd.read_csv(W+'/county_indicators.csv',dtype={'GEOID':str})
print('CSV last rows, cols, checks')
print(d.to_string(index=False))