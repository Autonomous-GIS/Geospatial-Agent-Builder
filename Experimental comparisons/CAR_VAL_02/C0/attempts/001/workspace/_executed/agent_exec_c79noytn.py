import os
os.environ['LOKY_MAX_CPU_COUNT']='2'
import geopandas as gpd,pandas as pd,numpy as np,mapclassify,matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib import patheffects
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(D/'counties.geojson')
pop=pd.read_csv(D/'county_population.csv',dtype={'GEOID':str})
pa=g.loc[g.STATEFP.eq('42')].merge(pop[['GEOID','population_2024']],on='GEOID',validate='one_to_one')
pa['density']=pa.population_2024/pa.CENSUSAREA
q=mapclassify.Quantiles(pa.density,k=5)
j=mapclassify.NaturalBreaks(pa.density,k=5)
pa['quantile_class']=q.yb+1
pa['natural_breaks_class']=j.yb+1
# map projected
m=pa.to_crs('EPSG:5070')
palette=['#eff3ff','#c6dbef','#9ecae1','#4292c6','#084594']
methods=[('quantile_class',q,'pa_density_map_a.png','A · QUANTILE CLASSIFICATION','Quantiles · five classes of nearly equal county count'),('natural_breaks_class',j,'pa_density_map_b.png','B · NATURAL BREAKS (JENKS)','Jenks natural breaks · five groups minimizing within-class variation')]
minimum=float(pa.density.min())
def interval_strings(bins):
    out=[]; low=minimum
    for b in bins:
        out.append(f'{low:,.1f}–{b:,.1f}')
        low=b
    return out
for col,cl,outfile,title,sub in methods:
    fig=plt.figure(figsize=(10,8),facecolor='white')
    ax=fig.add_axes([.035,.10,.70,.80])
    m.plot(ax=ax,column=col,cmap=plt.matplotlib.colors.ListedColormap(palette),vmin=1,vmax=5,edgecolor='#f7f8fa',linewidth=.65)
    m.boundary.plot(ax=ax,color='#657587',linewidth=.45)
    # All counties labeled with subtle halos for geographic readability.
    pts=m.geometry.representative_point()
    for x,y,name in zip(pts.x,pts.y,m.NAME):
        t=ax.text(x,y,name,ha='center',va='center',fontsize=4.65,color='#1e293b',zorder=5)
        t.set_path_effects([patheffects.withStroke(linewidth=1.35,foreground='white',alpha=.9)])
    ax.set_axis_off(); ax.set_aspect('equal')
    ax.set_title(title,loc='left',fontsize=16,fontweight='bold',color='#142a43',pad=13)
    fig.text(.035,.885,sub,fontsize=9.2,color='#526477')
    fig.text(.035,.855,'PENNSYLVANIA  |  COUNTY POPULATION DENSITY',fontsize=8.2,fontweight='bold',color='#31708e')
    # legend panel
    fig.text(.77,.78,'DENSITY\npeople per sq mi',fontsize=10,fontweight='bold',color='#142a43',linespacing=1.4)
    labels=interval_strings(cl.bins)
    # position entries; show upper break classes; class 1 starts at observed minimum
    for i,(rng,n) in enumerate(zip(labels,np.bincount(cl.yb,minlength=5))):
        yy=.69-i*.082
        fig.add_artist(Patch()) if False else None
        # color chip
        chip=plt.Rectangle((.77,yy-.015),.045,.035,transform=fig.transFigure,facecolor=palette[i],edgecolor='#8a9aaa',lw=.45)
        fig.add_artist(chip)
        fig.text(.83,yy+.004,f'{rng}',fontsize=8.3,color='#24364b',va='center')
        fig.text(.83,yy-.020,f'{n} counties',fontsize=7.2,color='#68798b',va='center')
    fig.text(.77,.205,'METHOD',fontsize=8,fontweight='bold',color='#31708e')
    desc=('Rank counties and split into five equal-count groups.\nBreaks depend on this dataset.' if col=='quantile_class' else 'Optimize five value clusters to reduce within-class\nvariation; unequal county counts are expected.')
    fig.text(.77,.163,desc,fontsize=7.5,color='#526477',linespacing=1.45)
    fig.text(.035,.045,'Population: 2024 county estimates  •  Area: county land area (sq mi) from input boundary attributes  •  Density = population ÷ area',fontsize=7.3,color='#596b7c')
    fig.text(.035,.022,'Sources: counties.geojson and county_population.csv supplied with this task. County boundaries shown; labels are county names.',fontsize=7.0,color='#7a8793')
    fig.savefig(W/outfile,dpi=260,bbox_inches='tight',facecolor='white')
    plt.close(fig)
# csv
q_ranges=interval_strings(q.bins); j_ranges=interval_strings(j.bins)
pa['quantile_range']=[q_ranges[x-1] for x in pa.quantile_class]
pa['natural_breaks_range']=[j_ranges[x-1] for x in pa.natural_breaks_class]
pa['quantile_class_n']=np.bincount(q.yb,minlength=5)[q.yb]
pa['natural_breaks_class_n']=np.bincount(j.yb,minlength=5)[j.yb]
out=pa[['GEOID','NAME','population_2024','CENSUSAREA','density','quantile_class','quantile_range','quantile_class_n','natural_breaks_class','natural_breaks_range','natural_breaks_class_n']].copy()
out=out.rename(columns={'NAME':'county_name','population_2024':'population_2024','CENSUSAREA':'land_area_sq_mi','density':'population_per_sq_mi'})
out['population_per_sq_mi']=out.population_per_sq_mi.round(3)
out['land_area_sq_mi']=out.land_area_sq_mi.round(3)
out=out.sort_values('GEOID')
out.to_csv(W/'county_classes.csv',index=False)
print('created',[(x.name,x.stat().st_size) for x in W.glob('pa_density_map_*.png')],(W/'county_classes.csv').stat().st_size)
print('q bins',q.bins,'counts',np.bincount(q.yb,minlength=5).tolist())
print('jenks bins',j.bins,'counts',np.bincount(j.yb,minlength=5).tolist())
print('class changed',sum(pa.quantile_class!=pa.natural_breaks_class),'of',len(pa))
print(out.head(3).to_string(index=False))