import pandas as pd,os
R=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'regional_change.csv'))
print(R[['estimator','state','year','estimate','change_2024_minus_2023','n_sites','n_counties']].to_string(index=False))