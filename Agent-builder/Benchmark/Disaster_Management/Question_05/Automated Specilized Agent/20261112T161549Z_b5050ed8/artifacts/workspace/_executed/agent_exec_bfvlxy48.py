import geopandas as gpd, os
from pathlib import Path
f=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'D02_regional.gpkg')
lan=f[f.DFIRM_ID=='42071C']
print(lan.groupby(['FLD_ZONE','ZONE_SUBTY'],dropna=False).size().to_string())
print('DFIRM counts',f.DFIRM_ID.value_counts().to_dict())
print('invalid regional',int((~f.geometry.is_valid).sum()),'invalid Lancaster',int((~lan.geometry.is_valid).sum()))