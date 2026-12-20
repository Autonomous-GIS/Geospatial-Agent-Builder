import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'king_elevation.py')
s=open(p).read()
s=s.replace("import numpy as np\nimport rasterio", "import numpy as np\nimport shapely\nimport rasterio")
s=s.replace("'inputs':{'county_file':cp.name,'county_feature_name':props['NAME'],'raster':meta},'geographic_validity_audit':audit", "'inputs':{'county_file':cp.name,'county_feature_name':props['NAME'],'raster':meta},'software_versions':{'python':__import__('platform').python_version(),'numpy':np.__version__,'rasterio':rasterio.__version__,'shapely':shapely.__version__},'geographic_validity_audit':audit")
open(p,'w').write(s)
