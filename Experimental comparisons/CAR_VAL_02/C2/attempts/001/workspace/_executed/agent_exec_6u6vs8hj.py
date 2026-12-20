import os, json, sys, platform
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, mapclassify, matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import to_hex

workspace=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR']); workspace.mkdir(exist_ok=True,parents=True)
# Read and filter; string IDs preserve leading zeros.
geo=gpd.read_file(data/'counties.geojson')
pop=pd.read_csv(data/'county_population.csv',dtype={'GEOID':str})
pa_geo=geo.loc[geo.STATEFP.astype(str).str.zfill(2)=='42'].copy()
pa_pop=pop.loc[pop.state_fips.eq(42)].copy()
assert len(pa_geo)==67 and len(pa_pop)==67
assert pa_geo.GEOID.is_unique and pa_pop.GEOID.is_unique
joined=pa_geo.merge(pa_pop[['GEOID','population_2024','county_name','state_name']],on='GEOID',how='left',validate='one_to_one',indicator=True)
assert (joined['_merge']=='both').all() and len(joined)==67
assert joined.population_2024.notna().all() and joined.CENSUSAREA.gt(0).all()
joined['density_per_sq_mi']=joined.population_2024/joined.CENSUSAREA
x=joined.density_per_sq_mi.to_numpy()
# Two standard, defensible within-sample approaches, both k=5.
q=mapclassify.Quantiles(x,k=5)
nj=mapclassify.NaturalBreaks(x,k=5)
print('quantile bins',q.bins,'counts',q.counts)
print('natural bins',nj.bins,'counts',nj.counts)
print('min/max/median',x.min(),x.max(),np.median(x),'skew',pd.Series(x).skew())
# classifier yb are zero-based classes. Ensure assigned and all bins populated.
joined['quantile_class']=q.yb+1
joined['natural_breaks_class']=nj.yb+1
assert sum(q.counts)==sum(nj.counts)==67 and (q.counts>0).all() and (nj.counts>0).all()

# Labels preserve classification breaks at useful precision; use 0-... and inclusive upper limit.
def class_labels(bins):
    labels=[]; lo=0.0
    for hi in bins:
        labels.append(f'{lo:,.1f}–{hi:,.1f}')
        lo=float(hi)
    return labels
q_labels=class_labels(q.bins); n_labels=class_labels(nj.bins)
joined['quantile_label']=[q_labels[c-1] for c in joined.quantile_class]
joined['natural_breaks_label']=[n_labels[c-1] for c in joined.natural_breaks_class]
# Data table includes per approach class number and readable interval.
cols=['GEOID','NAME','population_2024','CENSUSAREA','density_per_sq_mi','quantile_class','quantile_label','natural_breaks_class','natural_breaks_label']
out=joined[cols].rename(columns={'NAME':'county_name','CENSUSAREA':'land_area_sq_mi'}).sort_values('GEOID')
out.to_csv(workspace/'county_classes.csv',index=False,float_format='%.6f')

# Cartographic rendering in a regional equal-area projection.
m=joined.to_crs('EPSG:5070')
colors=[to_hex(c) for c in plt.get_cmap('YlOrRd')(np.linspace(.16,.88,5))]
figsize=(9,8)
for field, bins, labels, filename, title, method_note in [
 ('quantile_class',q.bins,q_labels,'pa_density_map_a.png','Pennsylvania county population density — Quantiles','Five quantile classes; approximately equal numbers of counties per class'),
 ('natural_breaks_class',nj.bins,n_labels,'pa_density_map_b.png','Pennsylvania county population density — Natural breaks','Five Fisher–Jenks-style natural-breaks classes; data-dependent clusters')]:
    fig,ax=plt.subplots(figsize=figsize)
    # Class polygons colored in ascending sequence, with understated county outlines.
    for c in range(1,6):
        part=m.loc[m[field].eq(c)]
        part.plot(ax=ax,color=colors[c-1],edgecolor='#ffffff',linewidth=.55)
    # state boundary on top for a clean edge
    m.dissolve().boundary.plot(ax=ax,color='#34404a',linewidth=1.0)
    patches=[Patch(facecolor=colors[i],edgecolor='none',label=f'{labels[i]}') for i in range(5)]
    leg=ax.legend(handles=patches,title='Residents per land sq. mile\n(class upper bounds inclusive)',loc='lower left',frameon=True,framealpha=.97,fontsize=9,title_fontsize=9,borderpad=.8,labelspacing=.55)
    leg.get_frame().set_edgecolor('#c8cdd2')
    ax.set_title(title,loc='left',fontsize=15,fontweight='bold',pad=14)
    ax.text(0,1.005,method_note,transform=ax.transAxes,fontsize=9.5,color='#444',va='bottom')
    ax.text(1,-.045,'Population: supplied 2024 county estimates • Area: supplied Census land area (sq mi)\nDensity = population ÷ land area • Source: provided local inputs',transform=ax.transAxes,ha='right',va='top',fontsize=8,color='#555')
    ax.set_axis_off(); ax.set_aspect('equal'); fig.tight_layout()
    fig.savefig(workspace/filename,dpi=220,bbox_inches='tight',facecolor='white')
    plt.close(fig)

# Compare county class transitions and make evidence available.
tab=pd.crosstab(joined.quantile_class,joined.natural_breaks_class)
print('cross-tab quantile rows / natural breaks columns\n',tab.to_string())
print('largest density counties',joined.nlargest(8,'density_per_sq_mi')[['NAME','density_per_sq_mi','quantile_class','natural_breaks_class']].to_string(index=False))
print('county class counts quantile',joined.quantile_class.value_counts().sort_index().to_dict())
print('county class counts natural',joined.natural_breaks_class.value_counts().sort_index().to_dict())
print('files',[(p.name,p.stat().st_size) for p in workspace.iterdir() if p.name in ['pa_density_map_a.png','pa_density_map_b.png','county_classes.csv']])
