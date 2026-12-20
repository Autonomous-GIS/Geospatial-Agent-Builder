import os, numpy as np, pandas as pd, geopandas as gpd, rasterio, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from shapely.geometry import box, mapping
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; os.makedirs(W,exist_ok=True)
# Inputs
tracts=gpd.read_file(D+'/tracts_pa.gpkg')
acs=pd.read_csv(D+'/acs_pa.csv',dtype={'GEOID':str})
county=tracts[(tracts.STATEFP=='42')&(tracts.COUNTYFP=='027')].copy()
assert len(county)==41 and county.GEOID.is_unique
acs_ct=acs[acs.GEOID.str.startswith('42027')].copy()
assert len(acs_ct)==41 and acs_ct.GEOID.is_unique
county=county.merge(acs_ct[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left',validate='one_to_one')
county['poverty_pct']=np.where(county.poverty_universe_est>0,county.below_poverty_est/county.poverty_universe_est*100,np.nan)
# Area-weight proxy: classify 30m raster by pixel center within each tract (raster CRS EPSG:5070).
with rasterio.open(D+'/landcover_pa.tif') as src:
    assert src.crs is not None and src.nodata==0
    ct=county.to_crs(src.crs)
    win=from_bounds(*ct.total_bounds,transform=src.transform).round_offsets().round_lengths()
    raster=src.read(1,window=win); transform=src.window_transform(win)
    labels=rasterize([(mapping(geom),i+1) for i,geom in enumerate(ct.geometry)],out_shape=raster.shape,transform=transform,fill=0,dtype='int16',all_touched=False)
    pixel_counts=[]; land_counts=[]; dev_counts=[]; dev_share=[]
    for i in range(1,len(ct)+1):
        pix=raster[labels==i]
        land=(pix!=0)&(pix!=11)
        dev=np.isin(pix,[21,22,23,24])
        pixel_counts.append(int(len(pix))); land_counts.append(int(land.sum())); dev_counts.append(int((dev&land).sum()))
        dev_share.append(float((dev&land).sum()/land.sum()*100) if land.sum() else np.nan)
county['raster_pixels_in_tract']=pixel_counts
county['valid_land_pixels']=land_counts
county['developed_pixels']=dev_counts
county['developed_land_pct']=dev_share
# Verify all joins/values
assert county.poverty_pct.notna().sum()==40 and county.developed_land_pct.notna().all()
assert ((county.below_poverty_est<=county.poverty_universe_est)|county.poverty_universe_est.eq(0)).all()
# CSV audit values
csv=county[['GEOID','NAMELSAD','poverty_universe_est','below_poverty_est','poverty_pct','raster_pixels_in_tract','valid_land_pixels','developed_pixels','developed_land_pct']].copy()
csv=csv.rename(columns={'NAMELSAD':'tract_name','poverty_universe_est':'poverty_universe_est','below_poverty_est':'below_poverty_est'})
csv.to_csv(os.path.join(W,'mapped_values.csv'),index=False,float_format='%.4f')
# Common map framing and style
ct4326=county.copy(); proj='EPSG:5070'; ctproj=ct4326.to_crs(proj)
# shared extent padded around Centre County
xmin,ymin,xmax,ymax=ctproj.total_bounds; dx=xmax-xmin; dy=ymax-ymin
padx=max(dx*.09,8000); pady=max(dy*.09,8000); extent=(xmin-padx,xmax+padx,ymin-pady,ymax+pady)
ctx=tracts.to_crs(proj); bbox=box(extent[0],extent[2],extent[1],extent[3]); ctx=ctx[ctx.intersects(bbox)&~((ctx.STATEFP=='42')&(ctx.COUNTYFP=='027'))]
outline=ctproj.dissolve()
colors=['#f7fbff','#deebf7','#9ecae1','#4292c6','#084594']
configs=[('poverty_pct','Estimated poverty rate','People below poverty / poverty-universe estimate (%)', [0,5,10,20,30,np.inf], ['0–5','>5–10','>10–20','>20–30','>30']),
         ('developed_land_pct','Developed-land share','Developed land / valid non-water land-cover pixels (%)', [0,10,25,50,75,np.inf], ['0–10','>10–25','>25–50','>50–75','>75'])]
for field,title,measure,edges,labels_txt in configs:
    fig,ax=plt.subplots(figsize=(9,8.2),facecolor='white')
    # surrounding Pennsylvania tracts, understated geographic context
    ctx.plot(ax=ax,color='#f0f1ef',edgecolor='white',linewidth=.25,zorder=1)
    values=ctproj[field]
    # lower bound included, upper break belongs to lower class
    codes=np.digitize(values.to_numpy(),edges[1:-1],right=True).astype(float)
    codes[values.isna().to_numpy()]=np.nan
    ctplot=ctproj.copy(); ctplot['_class']=codes
    ctplot.plot(column='_class',ax=ax,cmap=plt.matplotlib.colors.ListedColormap(colors),vmin=-.5,vmax=4.5,
                edgecolor='white',linewidth=.45,missing_kwds={'color':'#bdbdbd','edgecolor':'white'},zorder=2)
    outline.boundary.plot(ax=ax,color='#253746',linewidth=1.35,zorder=3)
    ax.set_xlim(extent[:2]); ax.set_ylim(extent[2:]); ax.set_aspect('equal'); ax.set_axis_off()
    ax.set_title('Centre County, Pennsylvania',loc='left',fontsize=18,fontweight='bold',color='#172b3a',pad=20)
    ax.text(0,1.002,title,transform=ax.transAxes,ha='left',va='bottom',fontsize=12,color='#4c6170')
    handles=[Patch(facecolor=colors[i],edgecolor='none',label=labels_txt[i]) for i in range(5)]
    handles.append(Patch(facecolor='#bdbdbd',edgecolor='none',label='No data'))
    leg=ax.legend(handles=handles,title=measure,loc='lower left',bbox_to_anchor=(.015,.02),ncol=2,
                  frameon=True,framealpha=.97,fontsize=9,title_fontsize=9,columnspacing=1.2,handlelength=1.5)
    leg.get_frame().set_edgecolor('#d2d9dd'); leg.get_frame().set_linewidth(.7)
    fig.text(.015,.012,'Tract boundaries; adjacent tracts shown in gray. Sources: supplied ACS estimates, tract boundaries, and land-cover raster. See design_note.md.',fontsize=8,color='#52636c')
    fig.subplots_adjust(left=.025,right=.985,top=.91,bottom=.12)
    out=os.path.join(W,'centre_poverty_map.png' if field=='poverty_pct' else 'centre_developed_map.png')
    fig.savefig(out,dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
print('files:',[(f,os.path.getsize(os.path.join(W,f))) for f in os.listdir(W) if f in ['centre_poverty_map.png','centre_developed_map.png','mapped_values.csv']])
print('extent',extent,'values missing',county[['GEOID','poverty_pct','developed_land_pct']].isna().sum().to_dict())
