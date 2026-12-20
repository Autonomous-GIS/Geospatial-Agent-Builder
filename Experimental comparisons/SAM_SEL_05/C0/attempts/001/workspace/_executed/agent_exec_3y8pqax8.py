from pyproj import Transformer
import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'));x=x[(x.state_fips==53)&(x.county_fips==33)].drop_duplicates(['site_num','latitude','longitude'])
t=Transformer.from_crs(4326,5070,always_xy=True)
pts={int(r.site_num):t.transform(r.longitude,r.latitude) for _,r in x.iterrows()}
import itertools,math
print({(a,b):round(math.dist(pts[a],pts[b])/1000,2) for a,b in itertools.combinations(pts,2)})