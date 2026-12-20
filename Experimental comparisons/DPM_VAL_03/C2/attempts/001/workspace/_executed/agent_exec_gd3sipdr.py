import geopandas, shapely, pyogrio, pyproj, pandas, os
print('versions',geopandas.__version__,shapely.__version__,pyogrio.__version__,pyproj.__version__,pandas.__version__)
print('workspace',os.environ['AGENT_WORKSPACE'])