import os,pandas as pd,numpy as np,geopandas as gpd,matplotlib.pyplot as plt
from matplotlib.patches import Patch
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(os.path.join(base,'acs_fl.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str}); tracts=gpd.read_file(os.path.join(base,'tracts_fl.gpkg'))
d=acs[(acs.state.astype(str).str.zfill(2)=='12')&(acs.county.astype(str).str.zfill(3)=='086')].copy(); d['GEOID']=d.GEOID.astype(str).str.zfill(11)
g=tracts[(tracts.STATEFP=='12')&(tracts.COUNTYFP=='086')].copy(); g['GEOID']=g.GEOID.astype(str).str.zfill(11)
assert len(d)==len(g)==707 and d.GEOID.is_unique and g.GEOID.is_unique
m=g.merge(d[['GEOID','NAME','median_household_income_usd_est','total_population_est']],on='GEOID',how='left',validate='one_to_one',indicator=True,suffixes=('_geometry','_data')); assert (m._merge=='both').all()
m=m.rename(columns={'NAME_data':'tract_label'}); v=m.median_household_income_usd_est; valid=v.notna(); qs=v[valid].quantile([.2,.4,.6,.8]).values
m['class_id']=pd.cut(v,[-np.inf,*qs,np.inf],labels=False,include_lowest=True)
colors=['#eff3ff','#c6dbef','#6baed6','#3182bd','#08519c']; labels=[]
for i in range(5):
 lo=v[valid].min() if i==0 else int(qs[i-1])+1
 hi=int(qs[i]) if i<4 else int(v[valid].max())
 labels.append(f'${lo:,.0f}–${hi:,.0f}')
m['map_class']=m.class_id.map(dict(enumerate(labels))).astype(object);m.loc[~valid,'map_class']='No estimate'
m[['GEOID','tract_label','median_household_income_usd_est','total_population_est','map_class']].sort_values('GEOID').to_csv(os.path.join(out,'mapped_values.csv'),index=False,na_rep='')
mp=m.to_crs('EPSG:5070'); fig=plt.figure(figsize=(13,10),facecolor='white')
fig.text(.055,.955,'MIAMI-DADE COUNTY',fontsize=11,color='#176B87',fontweight='bold')
fig.text(.055,.914,'Estimated median household income',fontsize=23,color='#162B3A',fontweight='bold')
fig.text(.055,.878,'Census tracts  •  U.S. dollars  •  each tract shown individually',fontsize=11,color='#526473')
ax=fig.add_axes([.035,.095,.70,.745]);ax.set_facecolor('#f4f7f8')
for i,c in enumerate(colors): mp[mp.class_id==i].plot(ax=ax,color=c,edgecolor='white',linewidth=.28,zorder=2)
mp[~valid].plot(ax=ax,color='#d9dfe3',edgecolor='white',linewidth=.28,zorder=2);mp.boundary.plot(ax=ax,color='#496271',linewidth=.42,zorder=3)
ax.set_aspect('equal');ax.axis('off');xmin,ymin,xmax,ymax=mp.total_bounds;px=(xmax-xmin)*.035;py=(ymax-ymin)*.025;ax.set_xlim(xmin-px,xmax+px);ax.set_ylim(ymin-py,ymax+py)
loc=fig.add_axes([.765,.66,.195,.22]);loc.set_facecolor('#f4f7f8'); fl=tracts.to_crs('EPSG:5070'); counties=fl.dissolve(by='COUNTYFP');counties.plot(ax=loc,color='#e7edf0',edgecolor='white',linewidth=.25);counties.loc[['086']].plot(ax=loc,color='#176B87',edgecolor='white',linewidth=.35);loc.axis('off');loc.set_aspect('equal');xx,yy,XX,YY=counties.total_bounds;loc.set_xlim(xx,XX);loc.set_ylim(yy,YY)
fig.text(.765,.895,'FLORIDA',fontsize=10,fontweight='bold',color='#526473');fig.text(.765,.635,'Miami-Dade highlighted',fontsize=8,color='#526473')
fig.text(.765,.565,'INCOME RANGE',fontsize=10,fontweight='bold',color='#162B3A')
legend_ax=fig.add_axes([.765,.315,.22,.235]);legend_ax.axis('off');handles=[Patch(facecolor=colors[i],edgecolor='none',label=labels[i]) for i in range(5)]+[Patch(facecolor='#d9dfe3',edgecolor='none',label='No estimate')];legend_ax.legend(handles=handles,loc='upper left',frameon=False,fontsize=9,labelspacing=1.05,handlelength=1.4,handleheight=1.0,borderpad=0)
med=float(v[valid].median());fig.text(.765,.263,'READING THE MAP',fontsize=9,fontweight='bold',color='#162B3A')
notes=f'{int(valid.sum())} of {len(m)} tracts have an estimate.\n{int((~valid).sum())} tracts are unclassified (gray).\n\nMedian of tract estimates: ${med:,.0f}.\nClasses use quintile breaks among\ntracts with reported values.'
fig.text(.765,.235,notes,fontsize=8.4,color='#526473',va='top',linespacing=1.45)
fig.text(.055,.055,'Source: supplied Florida tract estimates (acs_fl.csv); tract boundaries: tracts_fl.gpkg. Joined by 11-digit Census GEOID.',fontsize=8,color='#526473')
fig.text(.055,.034,'Estimate vintage is not specified in the supplied files. Tract median incomes are estimates, not exact household-level values.',fontsize=8,color='#526473')
fig.text(.965,.034,'MIAMI-DADE  •  FL',fontsize=8,color='#526473',ha='right',fontweight='bold')
fig.savefig(os.path.join(out,'miami_income_map.png'),dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
print('breaks=',qs,'classes=',labels,'valid=',int(valid.sum()),'missing=',int((~valid).sum()),'median=',med,'files=',[(x,os.path.getsize(os.path.join(out,x))) for x in ['miami_income_map.png','mapped_values.csv']])