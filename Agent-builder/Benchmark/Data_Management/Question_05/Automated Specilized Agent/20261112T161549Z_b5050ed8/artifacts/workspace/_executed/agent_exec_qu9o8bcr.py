import os,json,collections,sqlite3
from pathlib import Path
import pandas as pd
from shapely import wkt
from shapely.geometry import Point, shape
import fiona
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'facilities_brooklyn.csv',dtype={'uid':str,'nta2020':str,'geometry':str},low_memory=False)
# group stats
print('facgroup',df.facgroup.value_counts().to_dict())
print('service area cross domains')
print(pd.crosstab(df.facdomain,df.servarea).to_string())
print('optype values',df.optype.value_counts(dropna=False).to_dict())
print('capacity by captype',df.groupby(['captype'],dropna=False).size().to_dict())
print('facility source number',df.datasource.nunique(),'top sources',df.datasource.value_counts().head(12).to_dict())
print('zero coords row examples count and categories')
zero=df.latitude.eq(0)&df.longitude.eq(0)
print('zero coord crosstab',df.loc[zero,'facdomain'].value_counts().to_dict())
print(df.loc[zero,['uid','facname','address','facgroup','factype','datasource','servarea','geometry']].head(12).to_string(index=False))
# boundary info
with fiona.open(D/'nta_brooklyn.gpkg') as src:
 polys=[]; props=[]
 for ft in src: polys.append(shape(ft['geometry'])); props.append(dict(ft['properties']))
print('no points polygon attrs')
# calculate candidate with latlon
ass=[]; outers=[]
for _,r in df.iterrows():
 if not r.latitude or not r.longitude: ass.append(None); continue
 p=Point(r.longitude,r.latitude)
 hits=[pr['nta2020'] for g,pr in zip(polys,props) if g.covers(p)]
 ass.append(hits[0] if hits else None)
 if not hits: outers.append(r)
print([{k:p[k] for k in ['nta2020','ntaname','ntatype','shape_area']} for p in props if p['nta2020'] in set(props[i]['nta2020'] for i,g in enumerate(polys) if not any(g.covers(Point(r.longitude,r.latitude)) for r in df.itertuples() if r.latitude and r.longitude))])
# mismatch full
calc=pd.Series(ass); known=df.nta2020.notna() & df.latitude.ne(0)
mis=known & df.nta2020.reset_index(drop=True).ne(calc)
print('all mismatches:',df.loc[mis,['uid','facname','latitude','longitude','nta2020','datasource','servarea']].to_dict('records'))
print('outside valid rows',len(outers), 'outside categories',pd.DataFrame(outers).facdomain.value_counts().head(10).to_dict())
print('outside examples',df.loc[calc.isna()&df.latitude.ne(0),['facname','latitude','longitude','nta2020','facdomain','datasource','servarea']].head(12).to_dict('records'))
# duplicate coordinate groups
coord=df[~zero].groupby(['latitude','longitude']).size()
print('records nonzero',int((~zero).sum()),'unique coordinate pairs',len(coord),'coords repeated',int((coord>1).sum()),'records in repeated coordinate groups',int(coord[coord>1].sum()),'max multiplicity',int(coord.max()))
print('same coord and same name candidate rows count',int(df.loc[~zero].duplicated(['latitude','longitude','facname','datasource']).sum()))
# inspect gpkg metadata via sqlite
con=sqlite3.connect(D/'nta_brooklyn.gpkg')
print('gpkg tables',con.execute("select table_name,data_type,srs_id,min_x,min_y,max_x,max_y from gpkg_contents").fetchall())
print('srs records',con.execute('select srs_name,srs_id,organization,organization_coordsys_id,definition from gpkg_spatial_ref_sys').fetchall())
try: print('metadata rows',con.execute('select md_scope,md_standard_uri,mime_type,substr(metadata,1,700) from gpkg_metadata').fetchall())
except Exception as e: print('metadata unavailable',e)
con.close()
# coordinate ranges WKT
coords=[]
for s in df.geometry.dropna():
 g=wkt.loads(s); coords.append((g.x,g.y))
print('WKT ranges',min(x for x,y in coords),max(x for x,y in coords),min(y for x,y in coords),max(y for x,y in coords))
