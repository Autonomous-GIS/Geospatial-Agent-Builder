import geopandas as gpd, pandas as pd, os, numpy as np
w=os.environ['AGENT_WORKSPACE']; inp=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(w,'maricopa_roads_by_tract.gpkg'),layer='roads_by_tract')
c=pd.read_csv(os.path.join(w,'tract_road_inventory.csv'))
source=gpd.read_file(os.path.join(inp,'roads_az.gpkg'),layer='roads')
source=source[source.county_geoid.eq('04013')].to_crs(26912)
print('reopen',len(g),g.crs,g.geom_type.value_counts().to_dict(),g.columns.tolist())
print('tract summary',len(c),c.tract_geoid.nunique(), c.road_piece_count.sum(),c.total_road_length_m.sum())
print('gpkg sum',g.length_m.sum(),'stored geometry length diff m',abs(g.geometry.length.sum()-g.length_m.sum()))
print('source projected total m',source.geometry.length.sum(),'source lineids unique',source.LINEARID.nunique(),'duplicates lineid',len(source)-source.LINEARID.nunique())
print('source invalid/empty',(~source.geometry.is_valid).sum(),source.geometry.is_empty.sum())
print('tract ids range',c.tract_geoid.min(),c.tract_geoid.max(),'nulls',c.isna().sum().to_dict())
print('max unique / piece counts',c[['road_piece_count','unique_linearid_count']].max().to_dict())
