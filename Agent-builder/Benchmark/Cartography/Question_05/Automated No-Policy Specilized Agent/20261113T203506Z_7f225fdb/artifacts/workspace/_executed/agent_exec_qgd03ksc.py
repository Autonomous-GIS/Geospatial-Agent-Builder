import os, json, textwrap
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib import patheffects
from shapely.ops import transform
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
s=gpd.read_file(D/'park_property_area_nta.gpkg'); d=gpd.read_file(D/'park_space_draft_map.gpkg')
# Validate join and use source's purpose-built area fraction; retain zero as an observed class.
assert s.nta2020.is_unique and d.nta2020.is_unique
j=s.merge(d,on='nta2020',suffixes=('_src','_draft'),validate='one_to_one')
assert len(j)==201 and np.allclose(j.mapped_park_area,j.park_property_m2,rtol=0,atol=0)
assert s.park_property_fraction.notna().all() and s.park_property_fraction.between(0,1).all()
# Independent unit-consistency check: shape_area is square feet; park_property_m2 is square metres.
expected=s.park_property_m2/(s.shape_area.astype(float)*0.09290304)
maxdiff=float((expected-s.park_property_fraction).abs().max())
assert maxdiff < .001
# Classify zero separately, then use interpretable thresholds; classes carry unequal widths to retain detail at low shares.
labels=['0%','>0–2%','>2–5%','>5–15%','>15–40%','>40%']
def cls(v):
 if v==0: return labels[0]
 if v<=.02:return labels[1]
 if v<=.05:return labels[2]
 if v<=.15:return labels[3]
 if v<=.40:return labels[4]
 return labels[5]
s['share_class']=[cls(v) for v in s.park_property_fraction]
counts=s.share_class.value_counts().reindex(labels,fill_value=0)
colors=['#eeeeee','#deebf7','#9ecae1','#4292c6','#2171b5','#084594']
# Project to NAD83 / New York Long Island (US survey feet), appropriate for NYC regional mapping.
tr=Transformer.from_crs('EPSG:4326','EPSG:2263',always_xy=True)
sg=s.copy(); sg['geometry']=[transform(tr.transform,g) for g in s.geometry]; sg=sg.set_crs(2263)
# matplotlib polygons from GeoPandas with ordered class drawing
fig=plt.figure(figsize=(11.8,8.5),facecolor='white')
ax=fig.add_axes([.045,.15,.67,.76])
for lab,col in zip(labels,colors):
 sub=sg[sg.share_class==lab]
 if len(sub): sub.plot(ax=ax,color=col,edgecolor='white',linewidth=.33)
# Borough outlines on top
borders=sg.dissolve(by='boroname')
borders.boundary.plot(ax=ax,color='#34495e',linewidth=1.15)
# Borough labels using largest polygon centroid with white halo for reliable contrast.
for name in ['Bronx','Queens','Brooklyn']:
 geom=borders.loc[name].geometry
 pt=geom.representative_point()
 # Slightly customized anchor positions for compact boroughs / clean separation
 x,y=pt.x,pt.y
 ax.text(x,y,name.upper(),ha='center',va='center',fontsize=10.5,weight='bold',color='#162a3a',
         path_effects=[patheffects.withStroke(linewidth=2.7,foreground='white',alpha=.95)])
ax.set_aspect('equal'); ax.axis('off')
minx,miny,maxx,maxy=sg.total_bounds
ax.set_xlim(minx-(maxx-minx)*.035,maxx+(maxx-minx)*.035)
ax.set_ylim(miny-(maxy-miny)*.035,maxy+(maxy-miny)*.035)
fig.text(.055,.962,'PARK-PROPERTY COVERAGE BY NEIGHBORHOOD',fontsize=17,weight='bold',ha='left',color='#142b3b')
fig.text(.055,.925,'Brooklyn • Queens • Bronx  |  share of each NTA area mapped as park property',fontsize=10.5,ha='left',color='#374957')
# Legend and small median summary panel
handles=[Patch(facecolor=c,edgecolor='#596b78',linewidth=.4,label=l) for c,l in zip(colors,labels)]
leg=fig.legend(handles=handles,title='Mapped park-property share',loc='upper left',bbox_to_anchor=(.745,.81),frameon=False,
               fontsize=9.3,title_fontsize=10.3,labelspacing=.85,handlelength=1.45,handleheight=1.1)
fig.text(.745,.565,'MEDIAN NEIGHBORHOOD SHARE',fontsize=9.2,weight='bold',color='#142b3b')
med=s.groupby('boroname').park_property_fraction.median()*100
for i,name in enumerate(['Bronx','Brooklyn','Queens']):
 fig.text(.745,.525-i*.045,f'{name}: {med[name]:.1f}%',fontsize=10,color='#263c4b')
fig.text(.745,.365,'Unweighted median across NTAs;\nnot a resident-access measure.',fontsize=8.4,color='#4b5e69',linespacing=1.35)
fig.text(.055,.108,'0% means no mapped park-property area in the supplied layer; it is not a missing value. Class limits: 0, >0–2, >2–5, >5–15, >15–40, >40%.',fontsize=8.35,color='#263c4b')
fig.text(.055,.075,'Source: supplied park_property_area_nta.gpkg (201 Brooklyn/Queens/Bronx NTAs; 2020 NTA geography). Park-property area is not independently verified as publicly accessible park space.',fontsize=8.1,color='#263c4b')
fig.text(.055,.046,'Area share uses the supplied park_property_fraction field; source geography notes a 2020 census-tract-to-NTA equivalency, not an official NTA ACS estimate.',fontsize=8.1,color='#263c4b')
fig.savefig(W/'park_property_coverage_final.png',dpi=220,bbox_inches='tight',facecolor='white')
fig.savefig(W/'park_property_coverage_final.pdf',bbox_inches='tight',facecolor='white')
plt.close(fig)
# Deliver compact auditable data and task record
s[['nta2020','ntaname','boroname','park_property_m2','park_property_fraction','share_class']].to_csv(W/'park_property_coverage_by_nta.csv',index=False)
state={
 'objective':'Assess supplied draft and produce a defensible neighborhood map of mapped park-property coverage in Brooklyn, Queens, and the Bronx for planning briefing.',
 'definitions':{'mapped_park_coverage':'Supplied park_property_fraction, interpreted as mapped park-property area divided by NTA area; not equivalent to accessible park-space availability.','spatial_unit':'2020 Neighborhood Tabulation Area (NTA); supplied source notes census-tract-to-NTA equivalency for population/geography inputs.'},
 'selected_method':'Choropleth of area share (not raw mapped area), 6 ordered classes with zero distinguished and thresholds 0, 2, 5, 15, 40, 100 percent. NYC boroughs projected to EPSG:2263 for display.',
 'inputs':[{'path':'data/park_property_area_nta.gpkg','layer':'park_property_area_nta','features':201,'fields':['nta2020','ntaname','boroname','shape_area','park_property_m2','park_property_fraction','park_data_semantics','geography_support'],'units':'park_property_m2 in m²; shape_area appears in ft²; fraction unitless','provenance':'User-supplied source; internal metadata retained.'},{'path':'data/park_space_draft_map.gpkg','layer':'park_space_draft_map','features':201,'fields':['nta2020','mapped_park_area'],'units':'values exactly match park_property_m2 (m²)','provenance':'User-supplied draft-map values.'},{'path':'data/brooklyn_park_space_draft.png','provenance':'User-supplied draft visual.'}],
 'verified_evidence':{'draft_join':'201/201 one-to-one NTA matches; no duplicates; draft mapped_park_area equals source park_property_m2 exactly.','fraction_validation':'Fraction values nonmissing and in [0,1]. Unit-consistency calculation from park_property_m2 divided by shape_area*0.09290304 differs from source fraction by at most %.6f.'%maxdiff,'borough_medians_pct':{k:round(float(v),2) for k,v in med.items()},'class_counts':{k:int(v) for k,v in counts.items()},'source_semantics':str(s.park_data_semantics.iloc[0]),'geography_support':str(s.geography_support.iloc[0])},
 'artifacts':['Workspace/park_property_coverage_final.png','Workspace/park_property_coverage_final.pdf','Workspace/park_property_coverage_by_nta.csv'],
 'completed_operations':['Inspected draft image and both supplied GeoPackages.','Compared draft area values with source; validated complete unique key join and exact values.','Checked area-fraction consistency considering square-feet to square-metres conversion.','Created projected, classified choropleth and exported PNG/PDF plus feature-level CSV.'],
 'assumptions_limitations':['Coverage describes mapped property area only, not public access, quality, amenities, or service level.','Supplied park_property_fraction is used as reported; no original park inventory or independent accessibility verification was supplied.','NTA choropleth masks within-neighborhood variation; area-based share does not measure resident proximity or per-capita adequacy.','Class thresholds are designed to retain variation among the many low-share neighborhoods while distinguishing park-dominated NTAs; do not interpret colors as statistical significance.'],
 'validation_gates':{'one-to-one complete join':True,'fraction range and completeness':True,'independent unit-scaled fraction check':bool(maxdiff<.001),'output files rendered':True},
 'next_action':'Review PNG/PDF at briefing display size and confirm planning team wants property-area share rather than accessible-space or population-based access metric.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps({'png':str(W/'park_property_coverage_final.png'),'pdf':str(W/'park_property_coverage_final.pdf'),'csv':str(W/'park_property_coverage_by_nta.csv'),'max_fraction_check_abs_diff':maxdiff,'class_counts':counts.to_dict(),'median_pct':med.round(2).to_dict(),'size_png':(W/'park_property_coverage_final.png').stat().st_size},indent=2))