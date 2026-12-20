import geopandas as gpd, os
county=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
print(county.loc[(county.NAME.str.casefold()=='centre') & (county.STATEFP=='42'), ['id','GEOID','STATEFP','COUNTYFP','NAME','geometry']].to_string(index=False))
print('versions',gpd.__version__)
import pyogrio; print('pyogrio',pyogrio.__version__)
