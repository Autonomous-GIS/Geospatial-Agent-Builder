import geopandas as gpd, os, pandas as pd, numpy as np, json
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
ap=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg')); pop=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg')); fp=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
ap=ap[ap.boroname.eq('Brooklyn')].copy(); pp=pop[pop.boroname.eq('Brooklyn')].copy()
print('area records',len(ap),'unique id',ap.nta2020.nunique(),'pop records',len(pp),'unique id',pp.nta2020.nunique(),'footprint records BK',len(fp[fp.borough.isin(['B','Brooklyn'])]))
print('CRS',ap.crs,pp.crs,fp.crs)
print('valid geometries',ap.geometry.is_valid.sum(),len(ap),'population layer',pp.geometry.is_valid.sum(),len(pp))
print('empty geometries',ap.geometry.is_empty.sum(),pp.geometry.is_empty.sum())
print('null pop park summary',ap.total_population_estimate.isna().sum(),'null in pop file',pp.total_population_estimate.isna().sum())
merged=ap[['nta2020','total_population_estimate']].merge(pp[['nta2020','total_population_estimate']],on='nta2020',suffixes=('_park','_pop'),how='outer',indicator=True)
print('population match rows',merged._merge.value_counts().to_dict(),'values exact',np.allclose(merged.total_population_estimate_park,merged.total_population_estimate_pop,equal_nan=True))
shape=pd.to_numeric(ap.shape_area); frac_calc=ap.park_property_m2/(shape*0.09290304)
diff=(frac_calc-ap.park_property_fraction).abs()
print('fraction check abs err max',diff.max(),'median',diff.median(),'example',[(ap.iloc[i].nta2020,ap.iloc[i].park_property_fraction,float(frac_calc.iloc[i])) for i in range(3)])
v=ap[ap.total_population_estimate.notna()].copy();v['percap']=v.park_property_m2/v.total_population_estimate
print('valid pop n',len(v),'sum',v.total_population_estimate.sum(),'median pct',v.park_property_fraction.median()*100,'median percap',v.percap.median())
print('candidate csv exists',os.path.exists(os.path.join(W,'brooklyn_park_property_screen.csv')),os.path.getsize(os.path.join(W,'brooklyn_park_property_screen.csv')))
