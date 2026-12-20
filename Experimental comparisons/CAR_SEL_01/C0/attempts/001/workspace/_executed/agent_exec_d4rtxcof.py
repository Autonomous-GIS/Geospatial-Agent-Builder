import os, pandas as pd, numpy as np, geopandas as gpd, matplotlib.pyplot as plt, matplotlib as mpl
from matplotlib.patches import Patch, FancyBboxPatch
from matplotlib.ticker import FuncFormatter
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']; os.makedirs(out,exist_ok=True)
acs=pd.read_csv(os.path.join(base,'acs_fl.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str})
tracts=gpd.read_file(os.path.join(base,'tracts_fl.gpkg'))
# Miami-Dade County, Florida (state 12, county 086)
d=acs[(acs.state.astype(str).str.zfill(2)=='12') & (acs.county.astype(str).str.zfill(3)=='086')].copy()
d['GEOID']=d.GEOID.astype(str).str.zfill(11)
g=tracts[(tracts.STATEFP=='12')&(tracts.COUNTYFP=='086')].copy(); g['GEOID']=g.GEOID.astype(str).str.zfill(11)
assert len(d)==707 and len(g)==707 and d.GEOID.is_unique and g.GEOID.is_unique
m=g.merge(d[['GEOID','NAME','median_household_income_usd_est','total_population_est']],on='GEOID',how='left',validate='one_to_one',indicator=True)
assert (m._merge=='both').all()
val=m.median_household_income_usd_est; valid=val.notna(); qs=val[valid].quantile([.2,.4,.6,.8]).values
# quantile class bins. pd.cut with right-inclusive bounds; first class includes minimum.
bins=[-np.inf,*qs,np.inf]; m['class_id']=pd.cut(val,bins=bins,labels=False,include_lowest=True)
labels=[]
lo=val[valid].min()
for i,hi in enumerate(qs):
    labels.append(f'${lo:,.0f}–${hi:,.0f}' if i==0 else f'${qs[i-1]+1:,.0f}–${hi:,.0f}')
labels.append(f'${qs[-1]+1:,.0f}–${val[valid].max():,.0f}')
colors=['#eff3ff','#c6dbef','#6baed6','#3182bd','#08519c']
m['map_class']=m.class_id.map({i:labels[i] for i in range(5)}).astype(object)
m.loc[~valid,'map_class']='No estimate'
# CSV
csv=m[['GEOID','NAME','median_household_income_usd_est','total_population_est','map_class']].rename(columns={'NAME':'tract_label'}).sort_values('GEOID')
csv.to_csv(os.path.join(out,'mapped_values.csv'),index=False,na_rep='')
# Project and map
mp=m.to_crs('EPSG:5070')
fig=plt.figure(figsize=(13,10),facecolor='white')
# Header
fig.text(.055,.955,'MIAMI-DADE COUNTY',fontsize=11,color='#176B87',fontweight='bold',family='DejaVu Sans')
fig.text(.055,.914,'Estimated median household income',fontsize=23,color='#162B3A',fontweight='bold')
fig.text(.055,.878,'Census tracts • U.S. dollars • each tract shown individually',fontsize=11,color='#526473')
# main map axis
ax=fig.add_axes([.035,.095,.70,.745]); ax.set_facecolor('#f4f7f8')
# categories
for i,c in enumerate(colors):
    mp[mp.class_id==i].plot(ax=ax,color=c,edgecolor='white',linewidth=.28,zorder=2)
mp[~valid].plot(ax=ax,color='#d9dfe3',edgecolor='white',linewidth=.28,zorder=2)
mp.boundary.plot(ax=ax,color='#496271',linewidth=.42,zorder=3)
ax.set_aspect('equal'); ax.axis('off')
# view bounds with modest margins
xmin,ymin,xmax,ymax=mp.total_bounds; padx=(xmax-xmin)*.035; pady=(ymax-ymin)*.025
ax.set_xlim(xmin-padx,xmax+padx); ax.set_ylim(ymin-pady,ymax+pady)
# right hand panel
# locator state outline using all FL tracts, dissolved county polygons
loc=fig.add_axes([.765,.66,.195,.22]); loc.set_facecolor('#f4f7f8')
fl=tracts.to_crs('EPSG:5070')
# simplify visualization by dissolve by county, county shapes; state counties across Florida
counties=fl.dissolve(by='COUNTYFP')
counties.plot(ax=loc,color='#e7edf0',edgecolor='white',linewidth=.25)
counties.loc[['086']].plot(ax=loc,color='#176B87',edgecolor='white',linewidth=.35)
loc.axis('off'); loc.set_aspect('equal')
# Florida bounds
xminf,yminf,xmaxf,ymaxf=counties.total_bounds; loc.set_xlim(xminf,xmaxf);loc.set_ylim(yminf,ymaxf)
fig.text(.765,.895,'FLORIDA',fontsize=10,fontweight='bold',color='#526473')
fig.text(.765,.635,'Miami-Dade highlighted',fontsize=8,color='#526473')
# legend side panel
fig.text(.765,.565,'INCOME RANGE',fontsize=10,fontweight='bold',color='#162B3A')
legend_ax=fig.add_axes([.765,.315,.22,.235]); legend_ax.axis('off')
handles=[Patch(facecolor=colors[i],edgecolor='none',label=labels[i]) for i in range(5)]
handles.append(Patch(facecolor='#d9dfe3',edgecolor='none',label='No estimate'))
leg=legend_ax.legend(handles=handles,loc='upper left',frameon=False,fontsize=9,labelspacing=1.05,handlelength=1.4,handleheight=1.0,borderpad=0)
# note/stat box
nvalid=int(valid.sum()); missing=int((~valid).sum()); med=float(val[valid].median())
fig.text(.765,.263,'READING THE MAP',fontsize=9,fontweight='bold',color='#162B3A')
notes=f'{nvalid} of {len(m)} tracts have an estimate.\n{missing} tracts are unclassified (gray).\n\nCounty median across tract estimates: ${med:,.0f}.\nClasses use quintile breaks among\ntracts with reported values.'
fig.text(.765,.235,notes,fontsize=8.4,color='#526473',va='top',linespacing=1.45)
# footer
fig.text(.055,.055,'Source: supplied Florida tract estimates (acs_fl.csv); tract boundaries: tracts_fl.gpkg. Joined by 11-digit Census GEOID.',fontsize=8,color='#526473')
fig.text(.055,.034,'Estimate vintage is not specified in the supplied files. Tract median incomes are estimates, not exact household-level values.',fontsize=8,color='#526473')
fig.text(.965,.034,'MIAMI-DADE  •  FL',fontsize=8,color='#526473',ha='right',fontweight='bold')
path=os.path.join(out,'miami_income_map.png'); fig.savefig(path,dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
print('bins',qs,labels,'n',len(m),'valid',nvalid,'missing',missing,'median',med,'saved',os.path.getsize(path),'csv',os.path.getsize(os.path.join(out,'mapped_values.csv')))