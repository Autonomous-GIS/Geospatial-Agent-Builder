import pandas as pd,os
C=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'comparison_support.csv'))
print(C.tail(6).to_string(index=False))