import os
from pathlib import Path
import geopandas as gpd,numpy as np
from scipy.spatial import cKDTree
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
D=Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(D/'epa_2024_training_sites.gpkg');te=gpd.read_file(D/'epa_2024_withheld_sites.gpkg');trp=tr.to_crs(5070);tep=te.to_crs(5070)
hull=trp.geometry.union_all().convex_hull
inside=np.array([hull.covers(p) for p in tep.geometry]);dist,_=cKDTree(np.c_[trp.geometry.x,trp.geometry.y]).query(np.c_[tep.geometry.x,tep.geometry.y])
trainmean=tr.pm25_ug_m3.mean(); y=te.pm25_ug_m3.to_numpy(); baseline=np.repeat(trainmean,len(y))
print({'inside_hull':int(inside.sum()),'nearest_km_median':float(np.median(dist/1000)),'nearest_km_range':[float((dist/1000).min()),float((dist/1000).max())],'within20':int((dist/1000<=20).sum()),'within50':int((dist/1000<=50).sum()),'baseline_MAE':float(mean_absolute_error(y,baseline)),'baseline_RMSE':float(mean_squared_error(y,baseline)**.5),'baseline_R2':float(r2_score(y,baseline))})