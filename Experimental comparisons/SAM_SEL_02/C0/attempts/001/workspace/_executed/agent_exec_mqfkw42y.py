import statsmodels.api as sm, numpy as np
# partial correlate log densities given log area
la=np.log(x.area); lp=np.log(x.popdens); lr=np.log(x.roaddens)
rp=sm.OLS(lp,sm.add_constant(la)).fit().resid
rr=sm.OLS(lr,sm.add_constant(la)).fit().resid
from scipy.stats import pearsonr,spearmanr
print('partial linear correlation given log area',pearsonr(rp,rr))
# regression of pop density with road density and area logs
m=sm.OLS(lp,sm.add_constant(np.column_stack([lr,la]))).fit()
print(m.summary())