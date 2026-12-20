rows=[]
for geoid,county in c.iterrows():
 name=county.NAME; validpix,devpix,ras=rasters[geoid]; totalarea=validpix*.0009; devarea=devpix*.0009; km=road_segments[geoid][0]
 rows.append(dict(county=name,county_geoid=geoid,scale='county',grid_size_m=0,grid_cells=1,developed_grid_cells=1,land_area_km2=totalarea,developed_area_km2=devarea,developed_share_pct=100*devarea/totalarea,road_length_km=km,road_density_km_per_100km2=km/totalarea*100,road_km_per_developed_km2=km/devarea,median_grid_road_km_per_developed_km2=np.nan,spearman_rho_road_density_vs_dev_share=np.nan))
 for size in [10000,2000]:
  pix=ras[size].copy(); rg=road_segments[geoid][1][size].copy()
  cells=pix.merge(rg[['gx','gy','road_m']],on=['gx','gy'],how='left').fillna({'road_m':0})
  cells['area_km2']=cells.pixels*.0009
  cells['dev_km2']=cells.developed_pixels*.0009
  cells['road_km']=cells.road_m/1000
  cells['dev_share']=cells.developed_pixels/cells.pixels
  cells['road_density']=cells.road_km/cells.area_km2
  devcells=cells[cells.dev_km2>0]
  rho=spearmanr(cells.dev_share,cells.road_density).statistic if len(cells)>2 else np.nan
  rows.append(dict(county=name,county_geoid=geoid,scale=f'{size//1000}km_grid',grid_size_m=size,grid_cells=len(cells),developed_grid_cells=len(devcells),land_area_km2=cells.area_km2.sum(),developed_area_km2=cells.dev_km2.sum(),developed_share_pct=100*cells.dev_km2.sum()/cells.area_km2.sum(),road_length_km=cells.road_km.sum(),road_density_km_per_100km2=cells.road_km.sum()/cells.area_km2.sum()*100,road_km_per_developed_km2=cells.road_km.sum()/cells.dev_km2.sum(),median_grid_road_km_per_developed_km2=devcells.road_km.div(devcells.dev_km2).median(),spearman_rho_road_density_vs_dev_share=rho))
df=pd.DataFrame(rows)
print(df.to_string(index=False))