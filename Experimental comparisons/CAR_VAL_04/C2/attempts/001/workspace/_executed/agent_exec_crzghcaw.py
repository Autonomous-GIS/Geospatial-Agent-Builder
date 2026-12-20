import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read()
s=s.replace("import os, csv, math\nimport numpy as np", "import os, csv, math, hashlib\nimport numpy as np")
s=s.replace("import matplotlib.pyplot as plt\nfrom matplotlib.ticker", "import matplotlib.pyplot as plt\nimport matplotlib\nimport pyproj\nfrom matplotlib.ticker")
s=s.replace("fields = ['county','state','GEOID','elevation_value_units'", "fields = ['county','state','GEOID','source_sha256','software_versions','elevation_value_units'")
s=s.replace("row = {'county':'Centre','state':'Pennsylvania','GEOID':str(selected.iloc[0]['GEOID']),", "dem_hash = hashlib.sha256()\nwith open(DEM, 'rb') as source_file:\n    for block in iter(lambda: source_file.read(8 * 1024 * 1024), b''):\n        dem_hash.update(block)\nversions = f'rasterio {rasterio.__version__}; GDAL {rasterio.__gdal_version__}; geopandas {gpd.__version__}; numpy {np.__version__}; pyproj {pyproj.__version__}; matplotlib {matplotlib.__version__}'\nrow = {'county':'Centre','state':'Pennsylvania','GEOID':str(selected.iloc[0]['GEOID']),\n           'source_sha256':dem_hash.hexdigest(),'software_versions':versions,")
open(p,'w').write(s)
print('patched')