from scipy.stats import spearmanr
import pandas as pd
landrad={500:{30:100,57:93.71,69:99.54,80:100},1000:{30:100,57:83.33,69:99.742,80:99.08},2000:{30:95.11,57:88.48,69:99.08,80:99.77}}
y={30:6.5824,57:6.5759,69:6.9166,80:4.2159}
for r,a in landrad.items():print(r,spearmanr([a[i] for i in y],[y[i] for i in y]))