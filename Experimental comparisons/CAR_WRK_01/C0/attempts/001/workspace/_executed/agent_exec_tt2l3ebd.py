import os, pandas as pd, geopandas as gpd, numpy as np, rasterio, matplotlib.pyplot as plt
from rasterio.features import geometry_mask, geometry_window
from shapely.geometry import mapping
from pathlib import Path
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(exist_ok=True)
ac=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str}); ac=ac[(ac.state==42)&(ac.county==27)].copy()
alltracts=gpd.read_file(root/'tracts_pa.gpkg')
county=alltracts[(alltracts.STATEFP=='42')&(alltracts.COUNTYFP=='027')].copy().to_crs(5070)
counts=[]
with rasterio.open(root/'landcover_pa.tif') as ds:
 for _, row in county.iterrows():
  win=geometry_window(ds,[mapping(row.geometry)],boundless=True).round_offsets().round_lengths()
  arr=ds.read(1,window=win); transform=ds.window_transform(win)
  inside=geometry_mask([mapping(row.geometry)],out_shape=arr.shape,transform=transform,invert=True,all_touched=False)
  vals=arr[inside]; land=vals[(vals!=0)&(vals!=11)]
  dev=int(np.isin(land,[21,22,23,24]).sum())
  counts.append({'GEOID':row.GEOID,'land_pixels':int(land.size),'developed_pixels':dev,'developed_share_pct':100*dev/land.size if land.size else np.nan})
calc=pd.DataFrame(counts)
merged=county.merge(ac[['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est','median_household_income_usd_est']],on='GEOID',how='left',validate='one_to_one',suffixes=('','_acs')).merge(calc,on='GEOID',validate='one_to_one')
merged['tract_name']=merged['NAME_acs']
merged['poverty_rate_pct']=100*merged.below_poverty_est/merged.poverty_universe_est.replace(0,np.nan)
# deliver a tidy, fully auditable table of map inputs and derived measures
csvcols=['GEOID','tract_name','total_population_est','poverty_universe_est','below_poverty_est','poverty_rate_pct','median_household_income_usd_est','land_pixels','developed_pixels','developed_share_pct']
merged[csvcols].sort_values('GEOID').to_csv(out/'mapped_values.csv',index=False,float_format='%.4f')
# common page geometry and graphic language
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':'#203746','axes.titlecolor':'#203746'})
navy='#17384b'; muted='#596b73'; pale='#f3f1eb'; no_data='#d9d8d1'; white='#fffdfa'
poverty_bins=[0,5,10,15,25,np.inf]
poverty_labels=['<5%','5–<10%','10–<15%','15–<25%','≥25%']
pov_colors=['#fff0cf','#fbc777','#f29358','#d95743','#8d2637']
dev_bins=[0,10,25,50,75,np.inf]
dev_labels=['<10%','10–<25%','25–<50%','50–<75%','≥75%']
dev_colors=['#e5f1ec','#b6d9ca','#78b9a3','#348a79','#145347']
# adjacent tract context within a tight county-focused viewport
county_bounds=county.total_bounds
padx=(county_bounds[2]-county_bounds[0])*.075; pady=(county_bounds[3]-county_bounds[1])*.075
extent=(county_bounds[0]-padx,county_bounds[2]+padx,county_bounds[1]-pady,county_bounds[3]+pady)
context=alltracts.to_crs(5070)
context=context[context.geometry.intersects(county.unary_union.buffer(max(padx,pady)*1.4)) & (context.GEOID.str[:5]!='42027')]

def make_map(which):
 if which=='poverty':
  value='poverty_rate_pct'; bins=poverty_bins; labels=poverty_labels; colors=pov_colors
  filename='centre_poverty_map.png'; title='Estimated tract poverty'; sub='Share of the poverty-universe population below the poverty threshold'
  legend_title='BELOW POVERTY'; legend_sub='Percent of estimated poverty universe';
  note='ACS-style estimate • 1 tract has no rate (zero poverty-universe denominator)'
  caveat='Small-denominator rates can be volatile; use as a screening layer, not a tract ranking.'
  source='Source: supplied ACS tract estimates (Centre County, PA). Rate = below_poverty_est ÷ poverty_universe_est.'
 else:
  value='developed_share_pct'; bins=dev_bins; labels=dev_labels; colors=dev_colors
  filename='centre_developed_map.png'; title='Developed-land share'; sub='Share of valid land-cover pixels classified as developed (NLCD classes 21–24)'
  legend_title='DEVELOPED LAND'; legend_sub='Percent of valid land-cover pixels';
  note='30 m land-cover raster • water and zero/background cells excluded from denominator'
  caveat='Pixel-based share is a land-cover estimate; it is not zoning capacity or impervious-surface share.'
  source='Source: supplied Pennsylvania landcover_pa.tif; raster cell-center assignment to tract polygons.'
 vals=merged[value].to_numpy()
 cats=pd.cut(vals,bins=bins,right=False,labels=labels,include_lowest=True)
 fig=plt.figure(figsize=(12,9),facecolor=white)
 ax=fig.add_axes([.055,.145,.69,.75]); ax.set_facecolor('#f7f6f2'); ax.set_aspect('equal'); ax.axis('off')
 # low-contrast surrounding tract context
 if len(context): context.plot(ax=ax,color='#f0eee8',edgecolor='#d7d3ca',linewidth=.32,zorder=1)
 # no-data tract first
 missing=merged[merged[value].isna()]
 if len(missing):
  missing.plot(ax=ax,color=no_data,edgecolor=white,linewidth=.8,hatch='///',zorder=3)
 for lab,col in zip(labels,colors):
  part=merged[np.asarray(cats==lab)]
  if len(part): part.plot(ax=ax,color=col,edgecolor=white,linewidth=.72,zorder=4)
 county.boundary.plot(ax=ax,color=navy,linewidth=1.25,zorder=5)
 ax.set_xlim(extent[0],extent[1]); ax.set_ylim(extent[2],extent[3])
 # header and subtitle
 fig.text(.06,.955,'CENTRE COUNTY  /  PENNSYLVANIA',fontsize=10.3,fontweight='bold',color='#327f78',va='top',ha='left')
 fig.text(.06,.918,title,fontsize=23,fontweight='bold',color=navy,va='top',ha='left')
 fig.text(.06,.876,sub,fontsize=10.3,color=muted,va='top',ha='left')
 # legend rail
 fig.text(.775,.765,legend_title,fontsize=9,fontweight='bold',color='#327f78',va='top')
 fig.text(.775,.731,legend_sub,fontsize=8.7,color=muted,va='top')
 y=.675
 for lab,col in zip(labels,colors):
  fig.add_artist(plt.Rectangle((.777,y-.014),.026,.026,transform=fig.transFigure,facecolor=col,edgecolor='#b8c0bc',lw=.45))
  fig.text(.818,y,lab+'   ',fontsize=9.5,color=navy,va='center')
  y-=.052
 if len(missing):
  fig.add_artist(plt.Rectangle((.777,y-.014),.026,.026,transform=fig.transFigure,facecolor=no_data,edgecolor='#a6a49e',lw=.45,hatch='///'))
  fig.text(.818,y,'No estimate',fontsize=9,color=navy,va='center'); y-=.06
 # map reading guidance
 fig.text(.775,y-.012,'MAP NOTES',fontsize=8.7,fontweight='bold',color='#327f78',va='top')
 fig.text(.775,y-.046,caveat,fontsize=8.2,color=muted,va='top',linespacing=1.45,wrap=True)
 # north arrow, tucked into map whitespace
 ax.annotate('N',xy=(.94,.94),xytext=(.94,.875),xycoords='axes fraction',textcoords='axes fraction',ha='center',va='center',fontsize=9,fontweight='bold',color=navy,arrowprops=dict(arrowstyle='-|>',color=navy,lw=1.2),zorder=10)
 # scale bar: 10 km based on EPSG:5070 map coordinates
 x0=extent[0]+(extent[1]-extent[0])*.055; y0=extent[2]+(extent[3]-extent[2])*.06; length=10000
 ax.plot([x0,x0+length],[y0,y0],color=navy,lw=2.3,zorder=10,solid_capstyle='butt')
 ax.plot([x0,x0],[y0-(extent[3]-extent[2])*.007,y0+(extent[3]-extent[2])*.007],color=navy,lw=1,zorder=10)
 ax.plot([x0+length,x0+length],[y0-(extent[3]-extent[2])*.007,y0+(extent[3]-extent[2])*.007],color=navy,lw=1,zorder=10)
 ax.text(x0,y0+(extent[3]-extent[2])*.018,'10 km',ha='left',va='bottom',fontsize=8,color=navy,zorder=10)
 # shared footer with source / caveat and restrained folio
 fig.add_artist(Line2D([.06,.94],[.112,.112],transform=fig.transFigure,color='#d9ddd9',lw=.8))
 fig.text(.06,.087,source,fontsize=7.5,color=muted,va='top')
 fig.text(.06,.058,'Planning reference • tract estimates are aggregated indicators; boundaries and estimates may not align perfectly in time.',fontsize=7.3,color=muted,va='top')
 fig.text(.94,.058,'CENTRE COUNTY  |  PLANNING MAP',fontsize=7.1,color=muted,va='top',ha='right')
 fig.savefig(out/filename,dpi=200,facecolor=white,bbox_inches=None)
 plt.close(fig)
make_map('poverty'); make_map('developed')
# Design note records shared design, operational definitions, limitations and provenance
note='''# Centre County planning maps — design note

## Coordinated design
Both 12 × 9 in landscape maps use the same county-focused extent, projected coordinates (NAD83 / Conus Albers, EPSG:5070), hierarchy, typography, legend rail, contextual neighboring tract outlines, scale bar, north arrow, and footer. Centre County tracts are emphasized; adjacent tracts are a quiet gray reference. Thin white internal boundaries and a dark county outline make tract units readable. Sequential warm colors indicate poverty prevalence; sequential teal-green colors indicate developed-land share. The maps are intended to be read together, not as a bivariate classification.

## Measures and classification
- **Estimated tract poverty:** `100 × below_poverty_est / poverty_universe_est`, using the supplied tract-level estimate table. The mapped classes are `<5`, `5–<10`, `10–<15`, `15–<25`, and `≥25` percent. A zero denominator is undefined and shown as hatched no-data, not as zero poverty.
- **Developed-land share:** `100 × developed pixels / valid land-cover pixels` within each tract. Land-cover codes 21, 22, 23, and 24 (developed open space through high-intensity developed) count as developed. Code 0 (background/no coverage) and code 11 (open water) are excluded from the denominator; other nonzero classes are included. The supplied raster is 30 m, EPSG:5070. A pixel is assigned to a tract when its center lies inside the tract; shares are pixel-count ratios, not area-weighted model estimates. Classes are `<10`, `10–<25`, `25–<50`, `50–<75`, and `≥75` percent.

## Inputs, assumptions, limitations
Inputs are `acs_pa.csv`, `tracts_pa.gpkg`, and `landcover_pa.tif` supplied for this task. GEOID joins select state 42 / county 027 and cover all 41 Centre County tracts. Poverty estimates are not accompanied by uncertainty intervals in the supplied table; the 20-person poverty universe in tract 121 makes its estimate especially unstable. Raster class definitions are treated as NLCD-style classes from their numeric codes; the TIFF metadata does not identify a source year. Consequently these are planning-screening maps, not current-condition guarantees, parcel-level measurements, or land-use suitability/zoning determinations. Temporal alignment and estimate uncertainty should be checked before consequential decisions.

## Deliverables
`centre_poverty_map.png`, `centre_developed_map.png` (200 dpi); `mapped_values.csv` (one row per tract with source counts, derived percentages, and land-cover pixel counts); this design note.
'''
(out/'design_note.md').write_text(note,encoding='utf-8')
print('created',[(f.name,f.stat().st_size) for f in out.iterdir() if f.name in ['centre_poverty_map.png','centre_developed_map.png','mapped_values.csv','design_note.md']])
print('rows',len(merged),'poverty missing',merged.poverty_rate_pct.isna().sum(),'county total valid land cells',merged.land_pixels.sum())