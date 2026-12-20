import os, pandas as pd
W=os.environ['AGENT_WORKSPACE']; df=pd.read_csv(os.path.join(W,'threshold_check.csv'))
print(df.shape,df.isna().sum().to_dict(),df['GEOID'].nunique(),df['population'].sum())
print(df.loc[df.classification_changed,['GEOID','population','nearest_open_hospital_km']].to_string(index=False))
note='''# Centre County hospital-proximity threshold check

Reducing the cutoff from **10 km to 5 km** materially changes the tract classification. At 10 km, **29 of 41 tracts** (population **115,416**) are within the threshold and 12 tracts (43,160 people) are beyond it. At 5 km, **16 tracts** (70,402 people) are within and 25 tracts (88,174 people) are beyond.

Thus, **13 tracts and 45,014 residents** move from “within” at 10 km to “beyond” at 5 km—31.7% of tracts and 28.4% of the county population. No population is added or removed; the total remains 158,576. The beyond-threshold population more than doubles (+45,014; from 43,160 to 88,174). The result indicates that a substantial share of estimated population is in tracts whose representative point is 5–10 km from the nearest recorded open hospital, so conclusions are sensitive to the chosen cutoff.

## Method

Used 41 Centre County tracts and their Census internal points (not polygon centroids), ACS `total_population_est`, and all **264** hospital records with state `PA` and status exactly `OPEN` (all listed facility types). For each tract, calculated the nearest hospital’s great-circle distance (haversine; Earth radius 6,371.0088 km) using hospital coordinates. “Within” means distance **≤** cutoff; otherwise “beyond.” Distances are straight-line, not road or travel-time access. The CSV reports the nearest facility and distance per tract. Results describe these recorded inputs and do not establish clinical capacity or actual accessibility.
'''
open(os.path.join(W,'decision_note.md'),'w').write(note)
print('note words',len(note.split()))