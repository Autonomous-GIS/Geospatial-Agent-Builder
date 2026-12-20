import os
from pathlib import Path
import geopandas as gpd, numpy as np
s=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'park_property_area_nta.gpkg')
expected=s.park_property_m2/(s.shape_area.astype(float)*0.09290304)
diff=s.park_property_fraction-expected
print('fraction consistency using sq ft conversion', 'max_abs',diff.abs().max(),'median_abs',diff.abs().median(),'corr',np.corrcoef(s.park_property_fraction,expected)[0,1])
print('expected range',expected.min(),expected.max())
print('source vs derived example',list(zip(s.park_property_fraction.head(5).round(5),expected.head(5).round(5))))
print('attributes description')
print(s[['park_property_m2','park_property_fraction','shape_area','total_population_estimate','age65_count_estimate']].describe().to_string())
