import os, geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt, matplotlib as mpl
from matplotlib.patches import Patch
from pathlib import Path
from scipy.stats import spearmanr
W=Path(os.environ['AGENT_WORKSPACE']); R=Path(os.environ['AGENT_DATA_DIR'])
t=gpd.read_file(R/'tracts_az.gpkg',where="COUNTYFP = '005'").to_crs(26912)
df=pd.read_csv(W/'tract_road_values.csv',dtype={'tract_geoid':str})
t=t.merge(df[['tract_geoid','density_quintile','total_length_quintile','road_km_per_100_land_km2','road_length_km']],left_on='GEOID',right_on='tract_geoid')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.titlesize':12.5})
colors=mpl.colormaps['YlGnBu'](np.linspace(.22,.90,5))
fig,axs=plt.subplots(1,2,figsize=(14,9),facecolor='white'); fig.subplots_adjust(left=.045,right=.97,top=.815,bottom=.25,wspace=.11)
entries=[('density_quintile','road_km_per_100_land_km2','Road density · km / 100 km² land','Density quintile · observed range (km/100 km² land)'),('total_length_quintile','road_length_km','Total road length · km','Total-length quintile · observed range (km)')]
bounds=t.total_bounds; padx=(bounds[2]-bounds[0])*.035; pady=(bounds[3]-bounds[1])*.025
for i,(ax,(classcol,valcol,title,legend_title)) in enumerate(zip(axs,entries)):
    t.plot(column=classcol,ax=ax,categorical=True,cmap=mpl.colors.ListedColormap(colors),vmin=1,vmax=5,edgecolor='#f7f8fa',linewidth=.32,legend=False)
    t.boundary.plot(ax=ax,color='#687681',linewidth=.35,zorder=3)
    ax.set_xlim(bounds[0]-padx,bounds[2]+padx); ax.set_ylim(bounds[1]-pady,bounds[3]+pady); ax.set_aspect('equal'); ax.set_axis_off()
    ax.set_title(title,loc='left',fontweight='bold',pad=9,color='#142d3a')
    top=t.nlargest(3,valcol); top.boundary.plot(ax=ax,color='#b54b30',linewidth=1.05,zorder=4)
    # The compact highest-density urban tracts cluster tightly; label only rank 1 there to avoid collisions.
    labs=top.head(1) if i==0 else top
    for _,q in labs.iterrows():
        p=q.geometry.representative_point()
        # Place left-panel leader label away from the tiny contiguous urban polygons.
        offset=(26,16) if i==0 else (3,3)
        ax.annotate(str(q['NAME']),xy=(p.x,p.y),xytext=offset,textcoords='offset points',fontsize=7.5,color='#172b36',fontweight='bold',zorder=5,
                    arrowprops=dict(arrowstyle='-',color='#b54b30',lw=.65) if i==0 else None,
                    bbox=dict(boxstyle='round,pad=.18',fc='white',ec='#b54b30',lw=.55,alpha=.95))
    ax.annotate('N',xy=(.94,.94),xytext=(.94,.87),xycoords='axes fraction',ha='center',va='center',fontsize=9,fontweight='bold',arrowprops=dict(arrowstyle='-|>',color='#263c48',lw=1.2),color='#263c48')
    groups=t.groupby(classcol)[valcol]; patches=[]
    for k in range(1,6):
        s=groups.get_group(k); patches.append(Patch(facecolor=colors[k-1],edgecolor='none',label=f'{s.min():,.0f}–{s.max():,.0f}'))
    pos=.265 if i==0 else .73
    fig.legend(handles=patches,title=legend_title,loc='lower center',bbox_to_anchor=(pos,.145),ncol=5,frameon=False,fontsize=8,title_fontsize=8,handlelength=1.35,columnspacing=.9)
fig.suptitle('Mapped road infrastructure across Coconino County census tracts',x=.045,y=.977,ha='left',fontsize=19,fontweight='bold',color='#112b38')
fig.text(.045,.925,'Density emphasizes compact Flagstaff tracts; total length instead favors large rural tracts.',ha='left',fontsize=10.5,color='#344c58')
fig.text(.045,.085,'Five equal-count quantiles in each panel; class ranges shown, with breaks calculated separately. Red outlines mark each panel’s top three; density rank 1 is labeled.',ha='left',fontsize=8.5,color='#344c58')
fig.text(.045,.052,'Road lines tagged Coconino County (county_geoid 04005) were clipped to tract polygons; lengths measured in EPSG:26912. Density denominator: Census ALAND.',ha='left',fontsize=8.1,color='#344c58')
fig.text(.045,.024,'Source: supplied Arizona tract and roads GeoPackages. Quintiles are relative, not a shared numeric scale; see tract_road_values.csv and map_review.md.',ha='left',fontsize=8.1,color='#344c58')
fig.savefig(W/'coconino_road_map.png',dpi=240,bbox_inches='tight',facecolor='white'); plt.close(fig)
# Review/readme
rho=spearmanr(t.road_km_per_100_land_km2,t.road_length_km).statistic
D=t.nlargest(3,'road_km_per_100_land_km2'); L=t.nlargest(3,'road_length_km')
md=f'''# Map review: Coconino County tract-level road infrastructure

## Files and mapped measures
- `coconino_road_map.png` compares two tract-level views of mapped road-line length.
- `tract_road_values.csv` contains one record for each of the **39** Coconino County tracts, including both measures, land area, feature count, descending ranks, and separate quintile classes.

**Primary measure:** total length of supplied road-layer linework intersecting each tract, divided by Census `ALAND` (land area), expressed as **km of mapped line per 100 km² of land**. This controls for the enormous differences in tract area and makes it a concentration/density measure.

**Alternative representation:** total clipped road-line length in each tract (**km**, no area normalization). This is also reasonable, but it answers “where is the greatest total mapped network?” rather than “where is linework most concentrated per unit of land?” The map uses five equal-count quantiles for each measure, calculated separately; the matching colors therefore denote relative position within each panel, not equal numeric values between panels.

## What changes in the interpretation
The two representations substantially reorder the tracts: Spearman rank correlation is **{rho:.2f}** (n=39), and only **{(t.density_quintile==t.total_length_quintile).sum()} of 39** tracts remain in the same quintile. Density brings the compact Flagstaff urban tracts to the top; e.g. tract **{D.iloc[0].NAME}** (GEOID {D.iloc[0].GEOID}) has **{D.iloc[0].road_km_per_100_land_km2:,.0f} km/100 km²** but only **{D.iloc[0].road_length_km:,.1f} km** total, ranking **{int(D.iloc[0].rank_total_length_desc)}th** by total length. Conversely, the total-length leaders are extensive rural tracts: **{L.iloc[0].NAME}** (GEOID {L.iloc[0].GEOID}) has **{L.iloc[0].road_length_km:,.0f} km** total but just **{L.iloc[0].road_km_per_100_land_km2:,.0f} km/100 km²**, ranking **{int(L.iloc[0].rank_density_desc)}th** by density. Thus, total length makes the remote, very large tracts dominate, while density highlights the compact urban core. Neither measure is universally “right”; the useful choice depends on whether the question concerns network concentration or total network burden/extent.

Top three tracts by density (IDs in CSV): {', '.join(f'{q.NAME} ({q.GEOID})' for _,q in D.iterrows())}.  
Top three by total length: {', '.join(f'{q.NAME} ({q.GEOID})' for _,q in L.iterrows())}.

## Method and caveats
1. Selected tracts by state/county FIPS 04/005 and road features by `county_geoid = 04005` from the supplied GeoPackages. This yielded 39 tracts and 50,625 county-tagged road features.
2. Reprojected geometries from EPSG:4326 to **EPSG:26912** (UTM zone 12N). Intersected line features with tract polygons and summed in-tract intersection lengths by GEOID. Density denominator uses the supplied tract `ALAND` attribute (m²); `AWATER` is not included in land area.
3. All county-tagged line features were included; no filtering by road class/type was performed. The supplied line layer may include different mapped road/road-related classes. `intersecting_source_feature_count` is the number of source features intersecting each tract, not a count of unique named roads.
4. Lines coincident with shared tract boundaries can intersect both adjoining polygons; a small amount of boundary duplication is possible. The result measures mapped linework, not traffic, road quality, accessibility, population exposure, or actual on-the-ground completeness. No data vintage/date was provided in the inputs.

## Visual review
The paired map shows the county’s 39 tract polygons, separate relative quintile legends with observed ranges, north arrows, and highlighted top-three tracts. The density leaders cluster in the Flagstaff area and are too small to distinguish by outline alone at county scale; the highest-density tract is labeled there. The large rural geometry dominates the total-length panel. Read the CSV for precise values and full GEOIDs. Class ranges are shown separately for each panel, so do not compare shades as if they shared numeric breakpoints.
'''
(W/'map_review.md').write_text(md)
print('wrote map and review; rho',rho)
