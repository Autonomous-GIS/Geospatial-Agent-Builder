import os, json, textwrap, warnings
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.mask import mask
import matplotlib.pyplot as plt
import matplotlib as mpl
import matplotlib.patheffects as pe

root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(exist_ok=True,parents=True)
# Load and verify county geography.
tracts=gpd.read_file(root/'tracts_pa.gpkg')
assert tractracks if False else True
tracts['GEOID']=tracts.GEOID.astype(str)
centre=tracts[(tracts.STATEFP.astype(str)=='42')&(tracts.COUNTYFP.astype(str)=='027')].copy()
assert len(centre)==41 and centre.GEOID.is_unique and centre.geometry.is_valid.all() and not centre.geometry.is_empty.any()
# Join estimates using padded county code and exact 11-digit GEOID.
acs=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str})
acs['state']=acs.state.astype(str).str.zfill(2); acs['county']=acs.county.astype(str).str.zfill(3)
acs=acs[(acs.state=='42')&(acs.county=='027')].copy()
assert len(acs)==41 and acs.GEOID.is_unique and set(acs.GEOID)==set(centre.GEOID)
for c in ['poverty_universe_est','below_poverty_est']:
    acs[c]=pd.to_numeric(acs[c],errors='coerce')
acs['poverty_rate_pct']=np.where(acs.poverty_universe_est>0,100*acs.below_poverty_est/acs.poverty_universe_est,np.nan)
# Reproject polygons to the raster CRS; estimate developed area from center-in-polygon 30 m cells.
centre_p=centre.to_crs('EPSG:5070')
land_rows=[]
with rasterio.open(root/'landcover_pa.tif') as src:
    assert src.crs.to_epsg()==5070 and src.res==(30.0,30.0) and src.nodata==0
    cell_area=abs(src.res[0]*src.res[1])
    assert all(src.bounds.left <= x <= src.bounds.right for x in [centre_p.total_bounds[0],centre_p.total_bounds[2]])
    for _,row in centre_p.iterrows():
        arr,_=mask(src,[row.geometry.__geo_interface__],crop=True,filled=False,all_touched=False)
        # Nodata pixels are masked by rasterio; class 0 is also the declared nodata value.
        vals=arr[0].compressed().astype(np.uint8)
        valid=vals!=0
        dev=np.isin(vals,[21,22,23,24])
        nvalid=int(valid.sum()); ndev=int((valid & dev).sum())
        land_rows.append({'GEOID':row.GEOID,'developed_landcover_pixels':ndev,'valid_landcover_pixels':nvalid,
                          'developed_land_share_pct':100*ndev/nvalid if nvalid else np.nan,
                          'developed_area_est_km2':ndev*cell_area/1e6,
                          'valid_landcover_area_est_km2':nvalid*cell_area/1e6})
land=pd.DataFrame(land_rows)
# Prepare auditable values table.
values=(centre[['GEOID','NAME','ALAND']].rename(columns={'NAME':'tract_name','ALAND':'tract_land_area_m2'})
        .merge(acs[['GEOID','poverty_universe_est','below_poverty_est','poverty_rate_pct']],on='GEOID',validate='one_to_one')
        .merge(land,on='GEOID',validate='one_to_one'))
values['poverty_denominator_n']=values.poverty_universe_est
values['landcover_pixel_area_m2']=cell_area
values['valid_landcover_area_vs_tract_land_pct']=100*values.valid_landcover_area_est_km2*1e6/values.tract_land_area_m2
values=values[['GEOID','tract_name','tract_land_area_m2','below_poverty_est','poverty_universe_est','poverty_denominator_n','poverty_rate_pct','developed_landcover_pixels','valid_landcover_pixels','landcover_pixel_area_m2','developed_area_est_km2','valid_landcover_area_est_km2','developed_land_share_pct','valid_landcover_area_vs_tract_land_pct']].sort_values('GEOID')
assert len(values)==41 and values.GEOID.is_unique and values.valid_landcover_pixels.gt(0).all()
assert values.developed_land_share_pct.between(0,100).all()
assert values.poverty_rate_pct.isna().sum()==1 and values.loc[values.poverty_rate_pct.notna(),'poverty_rate_pct'].between(0,100).all()
values.to_csv(out/'mapped_values.csv',index=False,float_format='%.4f')

# Coordinated standalone choropleths: fixed geography/extent, CRS, page template and 0-100% numeric range.
plotdata=centre.merge(values[['GEOID','poverty_rate_pct','developed_land_share_pct']],on='GEOID',validate='one_to_one').to_crs('EPSG:5070')
county_outline=plotdata.geometry.union_all()
figspec=[
    ('poverty_rate_pct','Estimated population below poverty','Poverty rate among poverty-universe population (%)','Blues','centre_poverty_map.png', 'Input estimates: acs_pa.csv'),
    ('developed_land_share_pct','Developed-land share','Developed land-cover pixels / valid land-cover pixels (%)','YlGn','centre_developed_map.png','Input raster: landcover_pa.tif'),
]
for col,title,unit,cmapname,filename,srcnote in figspec:
    fig=plt.figure(figsize=(9.2,8.1),facecolor='white')
    ax=fig.add_axes([0.055,0.135,0.89,0.74])
    ax.set_facecolor('#f4f6f5')
    cmap=mpl.colormaps[cmapname].copy(); cmap.set_bad('#d9d9d9')
    norm=mpl.colors.Normalize(vmin=0,vmax=100)
    plotdata.plot(column=col,ax=ax,cmap=cmap,norm=norm,edgecolor='white',linewidth=0.7,
                  missing_kwds={'color':'#d9d9d9','edgecolor':'white','hatch':'///','label':'No estimate'})
    gpd.GeoSeries([county_outline],crs=plotdata.crs).boundary.plot(ax=ax,color='#27323a',linewidth=1.4,zorder=4)
    # Compact tract labels provide a stable link to mapped_values.csv; white halo for legibility.
    for _,r in plotdata.iterrows():
        p=r.geometry.representative_point()
        label=str(r.NAME)
        ax.text(p.x,p.y,label,ha='center',va='center',fontsize=5.4,color='#18232b',zorder=5,
                path_effects=[pe.withStroke(linewidth=1.4,foreground='white',alpha=.9)])
    minx,miny,maxx,maxy=plotdata.total_bounds
    padx=(maxx-minx)*.035; pady=(maxy-miny)*.035
    ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady); ax.set_aspect('equal'); ax.set_axis_off()
    fig.text(.06,.955,title,ha='left',va='top',fontsize=20,fontweight='bold',color='#18232b')
    fig.text(.06,.915,'Centre County, Pennsylvania  |  Census tracts  |  tract estimates',ha='left',va='top',fontsize=10.5,color='#48545d')
    fig.text(.06,.885,unit,ha='left',va='top',fontsize=9.3,color='#48545d')
    sm=mpl.cm.ScalarMappable(norm=norm,cmap=cmap); sm.set_array([])
    cax=fig.add_axes([.19,.085,.62,.018])
    cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=[0,20,40,60,80,100])
    cb.set_label(unit,fontsize=9,labelpad=5); cb.ax.tick_params(labelsize=8,length=2)
    fig.text(.06,.046,srcnote+'  |  Tract geography: tracts_pa.gpkg  |  CRS: NAD83 / Conus Albers (EPSG:5070)',ha='left',va='bottom',fontsize=7.2,color='#53606a')
    fig.text(.06,.025,'Equal linear color scale, 0–100%; separate legends describe distinct measures. Hatched gray = no estimate.',ha='left',va='bottom',fontsize=7.2,color='#53606a')
    fig.savefig(out/filename,dpi=240,bbox_inches='tight',facecolor='white')
    plt.close(fig)

note='''COORDINATED DESIGN NOTE — Centre County, Pennsylvania

Deliverables
- centre_poverty_map.png — estimated tract poverty rate.
- centre_developed_map.png — estimated share of valid land-cover pixels classified as developed.
- mapped_values.csv — joined tract estimates and derivation fields, keyed by 11-digit GEOID.

Geographic comparison and encoding
Both maps use the same 41 Centre County census tracts, tract outlines, extent, map-frame proportions, label treatment, projection (EPSG:5070, NAD83 / Conus Albers), and linear 0–100 percent color normalization. Each map has its own titled colorbar and sequential palette (blue for poverty, green for developed land). The two measures have different meanings; color similarity is not an invitation to compare a tract's colors across the maps. Tract names are printed on the maps, and GEOID plus exact mapped values are in mapped_values.csv. Hatched gray denotes missing poverty estimate.

Definitions and calculations
- Poverty rate (%) = 100 × below_poverty_est / poverty_universe_est from acs_pa.csv. A nonpositive or missing denominator is treated as no estimate, not zero.
- Developed-land share (%) = 100 × count of valid 30 m raster cells with codes 21, 22, 23, or 24 / count of valid (nonzero) raster cells whose centers fall within the tract. This is a pixel-count area approximation; each pixel is 900 m². Codes 21–24 are treated as developed classes. Raster nodata is 0. Polygons were reprojected to the raster's EPSG:5070; default center-in-polygon inclusion was used (not all-touched).
- CSV reports both counts, estimated areas, tract ALAND and valid raster area / ALAND as a coverage diagnostic.

Inputs, provenance and limitations
Inputs are the local files acs_pa.csv, landcover_pa.tif, and tracts_pa.gpkg. The ACS-like estimates are used as supplied; the CSV does not identify an estimate year, ACS release, uncertainty/margin of error, or source lineage. The raster has no source/year/class legend metadata beyond CRS, 30 m resolution, and nodata=0. The developed codes are interpreted using the familiar land-cover code convention for classes 21–24, but this input alone does not independently verify product, vintage, or accuracy. Consequently, neither map should be read as a dated trend or a current-condition measurement. Poverty estimates are not uncertainty-adjusted. In particular, tract 121 has poverty universe n=20 and an estimated rate of 100%, so that value is denominator-sensitive; it is shown as provided rather than hidden. Tract 112.02 has poverty universe 0 and is shown as no estimate. The pixel approach estimates land-cover composition, not parcel-level development; mixed 30 m cells and spatial aggregation remain limitations.

Validation
The tract geometry has 41 unique GEOIDs, valid nonempty polygons, and all 41 match one-to-one to the input estimates and raster-derived values. Raster CRS and resolution were checked; every tract has valid raster cells. Valid pixel area relative to tract ALAND ranges from 99.6% to 103.4% (the small deviations reflect center-based pixel allocation and boundary geometry); this is a coverage diagnostic, not a correction factor. Values remain missing when the poverty denominator is zero. Maps use separate legends despite both expressing percentages.
'''
(out/'design_note.txt').write_text(note)
# Inspect output metadata and summary for task record.
print('outputs',[(p.name,p.stat().st_size) for p in [out/'centre_poverty_map.png',out/'centre_developed_map.png',out/'mapped_values.csv',out/'design_note.txt']])
print('rows',len(values),'poverty missing',values.poverty_rate_pct.isna().sum(),'poverty range',values.poverty_rate_pct.min(),values.poverty_rate_pct.max(),'developed range',values.developed_land_share_pct.min(),values.developed_land_share_pct.max())
print('coverage % range',values.valid_landcover_area_vs_tract_land_pct.min(),values.valid_landcover_area_vs_tract_land_pct.max())
