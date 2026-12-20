import os, json, pandas as pd, geopandas as gpd, numpy as np, mapclassify, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import to_hex
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
geo=gpd.read_file(d/'counties.geojson'); pop=pd.read_csv(d/'county_population.csv',dtype={'GEOID':str})
pa=geo.loc[geo.STATEFP.astype(str).str.zfill(2)=='42'].merge(pop[['GEOID','population_2024']],on='GEOID',validate='one_to_one')
pa['density_per_sq_mi']=pa.population_2024/pa.CENSUSAREA
q=mapclassify.Quantiles(pa.density_per_sq_mi,k=5); nb=mapclassify.NaturalBreaks(pa.density_per_sq_mi,k=5)
pa['quantile_class']=q.yb+1; pa['natural_breaks_class']=nb.yb+1

def labs(bins):
    ret=[]; prev=0
    for i,b in enumerate(bins):
        ret.append(f'≤{b:,.1f}' if i==0 else f'({prev:,.1f}, {b:,.1f}]')
        prev=float(b)
    return ret
ql=labs(q.bins); nl=labs(nb.bins)
pa['quantile_label']=[ql[i-1] for i in pa.quantile_class]
pa['natural_breaks_label']=[nl[i-1] for i in pa.natural_breaks_class]
pa[['GEOID','NAME','population_2024','CENSUSAREA','density_per_sq_mi','quantile_class','quantile_label','natural_breaks_class','natural_breaks_label']].rename(columns={'NAME':'county_name','CENSUSAREA':'land_area_sq_mi'}).sort_values('GEOID').to_csv(w/'county_classes.csv',index=False,float_format='%.6f')
mp=pa.to_crs('EPSG:5070'); colors=[to_hex(x) for x in plt.get_cmap('YlOrRd')(np.linspace(.16,.88,5))]
for field,bins,labels,file,title,subtitle in [
 ('quantile_class',q.bins,ql,'pa_density_map_a.png','Pennsylvania county population density — Quantiles','Five quantile classes; approximately equal numbers of counties per class'),
 ('natural_breaks_class',nb.bins,nl,'pa_density_map_b.png','Pennsylvania county population density — Natural breaks','Five natural-breaks classes; data-dependent clusters')]:
    fig=plt.figure(figsize=(10,8.7),facecolor='white')
    ax=fig.add_axes([.035,.22,.93,.67])
    for c in range(1,6): mp.loc[mp[field].eq(c)].plot(ax=ax,color=colors[c-1],edgecolor='white',linewidth=.5)
    mp.dissolve().boundary.plot(ax=ax,color='#34404a',linewidth=1)
    ax.set_axis_off(); ax.set_aspect('equal')
    fig.text(.035,.965,title,fontsize=16,fontweight='bold',ha='left',va='top')
    fig.text(.035,.923,subtitle,fontsize=10.5,color='#444',ha='left',va='top')
    handles=[Patch(facecolor=colors[i],edgecolor='none',label=labels[i]) for i in range(5)]
    fig.legend(handles=handles,title='Residents per land sq. mile',loc='lower center',bbox_to_anchor=(.5,.075),ncol=5,frameon=True,framealpha=1,edgecolor='#c8cdd2',fontsize=8.8,title_fontsize=9,labelspacing=.7,columnspacing=1.1,handlelength=1.5)
    fig.text(.965,.018,'Population: supplied 2024 county estimates • Area: supplied Census land area (sq mi)\nDensity = population ÷ land area • Source: provided local inputs',fontsize=8,ha='right',va='bottom',color='#555')
    fig.savefig(w/file,dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
# geographic group lists for concise comparison evidence
print('Q class names')
for k in range(1,6): print(k,', '.join(pa.loc[pa.quantile_class==k,'NAME'].tolist()))
print('Natural class names')
for k in range(1,6): print(k,', '.join(pa.loc[pa.natural_breaks_class==k,'NAME'].tolist()))
print('Cross-tab\n',pd.crosstab(pa.quantile_class,pa.natural_breaks_class).to_string())
