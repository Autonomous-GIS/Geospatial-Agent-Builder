import os, numpy as np, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
# Read source fields while preserving FIPS leading zeros.
df=pd.read_csv(root+'/acs_fl.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
data=df.loc[(df['state']=='12') & (df['county']=='086')].copy()
geo=gpd.read_file(root+'/tracts_fl.gpkg',where="COUNTYFP = '086'")
# Normalize validated stable geographic ID and join one-to-one.
data['GEOID']=data.GEOID.str.strip()
geo['GEOID']=geo.GEOID.astype('string').str.strip()
assert data.GEOID.notna().all() and geo.GEOID.notna().all()
assert not data.GEOID.duplicated().any() and not geo.GEOID.duplicated().any()
assert set(data.GEOID)==set(geo.GEOID), (len(data),len(geo),len(set(data.GEOID)-set(geo.GEOID)),len(set(geo.GEOID)-set(data.GEOID)))
joined=geo.merge(data[['GEOID','NAME','median_household_income_usd_est']],on='GEOID',how='left',validate='one_to_one',indicator=True)
assert (joined['_merge']=='both').all() and len(joined)==len(geo)==707
metric='median_household_income_usd_est'; valid=joined[metric].dropna()
# Five equal-count quantile classes, calculated from valid tracts; ties checked.
q=valid.quantile([.2,.4,.6,.8]).to_numpy()
assert np.all(np.diff(q)>0)
bins=[-np.inf,*q,np.inf]
joined['class_id']=pd.cut(joined[metric],bins=bins,labels=False,include_lowest=True).astype('Int64')
labels=['≤ $50,318','$50,319–$65,778','$65,779–$80,891','$80,892–$105,788','> $105,788']
joined['income_class']=joined['class_id'].map({i:labels[i] for i in range(5)}).fillna('No data')
counts=joined['class_id'].value_counts().sort_index().tolist()
assert counts==[138]*5 and joined[metric].isna().sum()==17
# Presentation projection for the continental US / Florida region.
mapg=joined.to_crs('EPSG:5070')
county_outline=mapg.dissolve()
colors=['#ffffd9','#c7e9b4','#7fcdbb','#41b6c4','#225ea8']
fig=plt.figure(figsize=(12,10),facecolor='white')
gs=fig.add_gridspec(1,2,width_ratios=[1.2,0.64],left=.055,right=.97,top=.84,bottom=.14,wspace=.035)
ax=fig.add_subplot(gs[0,0]); side=fig.add_subplot(gs[0,1]); side.axis('off')
# Render categories in ascending income order.
for i,c in enumerate(colors):
    part=mapg[mapg.class_id==i]
    if len(part): part.plot(ax=ax,color=c,edgecolor='white',linewidth=.25,zorder=2)
missing=mapg[mapg[metric].isna()]
if len(missing): missing.plot(ax=ax,color='#d9dde2',edgecolor='white',linewidth=.25,zorder=2)
county_outline.boundary.plot(ax=ax,color='#344054',linewidth=.9,zorder=3)
ax.set_aspect('equal'); ax.set_axis_off()
ax.set_title('MIAMI-DADE COUNTY',loc='left',fontsize=11,fontweight='bold',color='#475467',pad=13)
# Add cartographic plot padding without clipping county or detached polygons.
x0,y0,x1,y1=mapg.total_bounds
ax.set_xlim(x0-(x1-x0)*.055,x1+(x1-x0)*.055)
ax.set_ylim(y0-(y1-y0)*.04,y1+(y1-y0)*.04)
fig.suptitle('Estimated median household income by census tract',x=.055,y=.955,ha='left',fontsize=20,fontweight='bold',color='#101828')
fig.text(.055,.91,'Miami-Dade County, Florida  |  U.S. dollars  |  Supplied tract estimates; reference period not stated',ha='left',fontsize=10.5,color='#475467')
# Sidebar legend, range notes and context.
side.text(.03,.95,'INCOME ESTIMATE',transform=side.transAxes,fontsize=10,fontweight='bold',color='#344054',va='top')
side.text(.03,.905,'Five equal-count groups',transform=side.transAxes,fontsize=9.5,color='#667085',va='top')
for i,(lab,col,n) in enumerate(zip(labels,colors,counts)):
    y=.835-i*.083
    side.add_patch(plt.Rectangle((.03,y-.022),.075,.045,transform=side.transAxes,facecolor=col,edgecolor='#ffffff',lw=.7,clip_on=False))
    side.text(.135,y,lab,transform=side.transAxes,va='center',fontsize=10,color='#101828')
    side.text(.98,y,f'n = {n}',transform=side.transAxes,va='center',ha='right',fontsize=8.5,color='#667085')
y=.835-5*.083
side.add_patch(plt.Rectangle((.03,y-.022),.075,.045,transform=side.transAxes,facecolor='#d9dde2',edgecolor='#ffffff',lw=.7,clip_on=False))
side.text(.135,y,'No estimate',transform=side.transAxes,va='center',fontsize=10,color='#101828')
side.text(.98,y,'n = 17',transform=side.transAxes,va='center',ha='right',fontsize=8.5,color='#667085')
side.plot([.03,.98],[.34,.34],transform=side.transAxes,color='#d0d5dd',lw=.8)
side.text(.03,.30,'HOW TO READ',transform=side.transAxes,fontsize=9,fontweight='bold',color='#344054',va='top')
side.text(.03,.26,'Each tract is colored by its estimated\nmedian household income. Classes are\nquintiles of the 690 tracts with a value;\ncut points are specific to this county.',transform=side.transAxes,fontsize=9.1,color='#475467',va='top',linespacing=1.45)
side.text(.03,.135,'Area-level estimates describe tracts, not\nindividual households. Gray indicates a\nmissing estimate, not zero income.',transform=side.transAxes,fontsize=9,color='#475467',va='top',linespacing=1.45)
fig.text(.055,.078,'Source: supplied ACS-labeled tract estimates (acs_fl.csv) and Florida census tract boundaries (tracts_fl.gpkg).',ha='left',fontsize=8.3,color='#667085')
fig.text(.055,.05,'Classification: quintiles among valid values. Map projection: NAD83 / Conus Albers (EPSG:5070).',ha='left',fontsize=8.3,color='#667085')
out=os.path.join(ws,'miami_income_map.png')
fig.savefig(out,dpi=300,bbox_inches='tight',facecolor='white')
plt.close(fig)
# Deliver a tract-level table preserving missing values.
outcsv=os.path.join(ws,'mapped_values.csv')
export=joined[['GEOID','NAME','median_household_income_usd_est','income_class']].copy()
export=export.rename(columns={'NAME':'tract_name','median_household_income_usd_est':'median_household_income_usd_est'})
export['state_fips']='12'; export['county_fips']='086'
export=export[['GEOID','state_fips','county_fips','tract_name','median_household_income_usd_est','income_class']].sort_values('GEOID')
export.to_csv(outcsv,index=False,na_rep='')
# Metadata to document evidence, choices, known limitations and validation.
meta=f'''# Miami-Dade County tract-level estimated median household income map

## Deliverables
- `miami_income_map.png` — report-ready choropleth.
- `mapped_values.csv` — one record per Miami-Dade census tract, including the mapped estimate and class. Blank estimate cells remain missing, not zero.

## Data and geography
- Attribute input: `acs_fl.csv` (provided). Mapped field: `median_household_income_usd_est`; unit: U.S. dollars per household, as named in the input.
- Geometry input: `tracts_fl.gpkg` (provided); census tracts, filtered using county FIPS `086` and state FIPS `12`.
- Geographic identifier: 11-digit tract GEOID (`state + county + tract`), normalized as text and joined one-to-one. All {len(geo)} Miami-Dade polygons matched exactly; no unmatched or duplicate GEOIDs.
- Both inputs identify Florida and the tract records label Miami-Dade County. The supplied files do not specify the estimate reference period, ACS release/table/line, uncertainty, or boundary vintage. No period or margin of error is inferred here.

## Measure, missingness, and classification
- The mapped quantity is the supplied estimated median household income; no rate, adjustment, inflation conversion, or other transformation was made.
- {len(joined)} tracts are mapped: {len(valid)} have a numeric estimate and {joined[metric].isna().sum()} have no estimate. Missing estimates are gray and are not interpreted as zero.
- Classification: five equal-count quantile classes calculated from nonmissing Miami-Dade values only. Each class contains {counts[0]} tracts. County-specific cut points (values are integer-dollar estimates):
  1. ≤ $50,318 (quantile cutoff ${q[0]:,.1f})
  2. $50,319–$65,778 (cutoffs ${q[0]:,.1f}–${q[1]:,.1f})
  3. $65,779–$80,891 (cutoffs ${q[1]:,.1f}–${q[2]:,.1f})
  4. $80,892–$105,788 (cutoffs ${q[2]:,.1f}–${q[3]:,.1f})
  5. > $105,788
- The breaks describe relative rank within this county and should not be used to compare other counties or years without applying a consistent classification. Map colors progress from lighter/lower to darker/higher; gray denotes missing.

## Cartography and reproducibility
- Source geometries are in EPSG:4326 and were projected for display to NAD83 / Conus Albers (EPSG:5070). No area-based calculation was performed.
- All geometries are multipolygons; source CRS is defined; the 707 selected tract geometries are nonempty and valid. No geometry repair was needed.
- Processing used GeoPandas, pandas, NumPy, Matplotlib, and the provided local inputs. The join was a validated one-to-one left merge; the set of GEOIDs in the filtered attribute and geometry data matched exactly.
- The map uses a sequential five-color palette and restrained white tract boundaries. The source files provide no publication date/vintage metadata; reference period is explicitly marked as not stated on the map.

## Interpretation note
A tract-level choropleth describes area-level estimates and does not show the distribution of income among households within a tract. Classification emphasizes relative differences and does not imply precise or statistically significant differences. The supplied data include no uncertainty estimates, so statistical significance cannot be assessed.
'''
open(os.path.join(ws,'map_metadata.md'),'w',encoding='utf-8').write(meta)
print('created',out,os.path.getsize(out),'png bytes;',outcsv,os.path.getsize(outcsv),'csv bytes; metadata bytes',len(meta))
print('quantile',q,'counts',counts,'rows',len(export),'map bounds',mapg.total_bounds,'CRS',mapg.crs)
