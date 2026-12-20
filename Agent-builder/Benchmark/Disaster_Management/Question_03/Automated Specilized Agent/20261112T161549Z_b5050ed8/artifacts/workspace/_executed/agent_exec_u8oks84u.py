import os,textwrap
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import matplotlib.patches as patches
from matplotlib.lines import Line2D
import geopandas as gpd,pandas as pd,numpy as np
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR']
# Rerun map-generation artifact script after shortening colliding footer
src=open(os.path.join(W,'_executed','agent_exec_56bjpesq.py')).read()
old="fig.text(.06,.025,'*Assumes uniform population within each tract; not a count of people inundated or harmed. Footprint source, method, timestamp and observed/modelled status undocumented. Not for operational use.',fontsize=7.8,color='#73343b');fig.text(.94,.025,'CRS: NAD83 / UTM zone 18N (EPSG:26918)  •  Sources: supplied project files',fontsize=7.0,color='#536779',ha='right')"
new="fig.text(.06,.025,'*Uniform within-tract allocation; not impacted persons. Footprint provenance, timing and observed/modelled status are undocumented; retrospective screening only.',fontsize=7.8,color='#73343b')"
assert old in src
exec(src.replace(old,new))
# Build a two-page internal sitrep PDF in landscape letter
map_img=mpimg.imread(os.path.join(W,'ida_2021_lancaster_incident_map.png'))
gauge_img=mpimg.imread(os.path.join(W,'ida_2021_lancaster_gauge_window.png'))
tract=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs(26918)
foot=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918);fu=foot.geometry.union_all()
tract['pop']=pd.to_numeric(tract.P1_001N);tract['overlap_km2']=tract.geometry.intersection(fu).area/1e6;tract['estimate']=tract.pop*tract.geometry.intersection(fu).area/tract.area
ix=tract[tract.overlap_km2>0].sort_values('estimate',ascending=False)
q=pd.read_csv(os.path.join(D,'conestoga_gauge_daily_2021.csv'),parse_dates=['date'])
report=os.path.join(W,'ida_2021_lancaster_situation_report.pdf')
blue='#17324d'; muted='#536779'; red='#73343b'; line='#c8d3db'
def block(fig,x,y,title,text,width,fontsize=9.3,lh=1.35,title_size=11,color=blue):
 fig.text(x,y,title,fontsize=title_size,fontweight='bold',color=color,va='top')
 lines=textwrap.fill(text,width=width)
 fig.text(x,y-.035,lines,fontsize=fontsize,color='#263746',va='top',linespacing=lh)
with PdfPages(report) as pdf:
 # Page 1
 fig=plt.figure(figsize=(11,8.5),facecolor='white')
 fig.text(.05,.955,'RETROSPECTIVE INTERNAL SITUATION REPORT',fontsize=17,fontweight='bold',color=blue)
 fig.text(.05,.916,'Hurricane Ida flooding  |  Lancaster County, Pennsylvania  |  Supplied project data only',fontsize=10,color=muted)
 fig.add_artist(plt.Line2D([.05,.95],[.895,.895],transform=fig.transFigure,color=line,lw=1))
 ax=fig.add_axes([.035,.175,.69,.69]);ax.imshow(map_img);ax.axis('off')
 fig.text(.75,.85,'SITUATION ASSESSMENT',fontsize=11,fontweight='bold',color=blue)
 summary=('The supplied Ida footprint comprises 29 polygons (0.798 km²) in central Lancaster County and intersects five 2020 census tracts. An area-weighted allocation of tract population yields about 864 residents spatially allocated inside the mapped footprint. This is a screening estimate—not a verified count of people flooded, present, displaced, or harmed.')
 fig.text(.75,.81,textwrap.fill(summary,width=41),fontsize=9.1,color='#263746',va='top',linespacing=1.35)
 fig.text(.75,.575,'KEY INDICATORS',fontsize=11,fontweight='bold',color=blue)
 rows=[('~864','area-weighted population estimate*'),('0 / 114','school points in footprint'),('~498 m','nearest school point: Burrowes Sch'),('13,800 cfs','provided daily gauge maximum, 2 Sep 2021')]
 yy=.535
 for val,lab in rows:
  fig.text(.75,yy,val,fontsize=12,fontweight='bold',color='#b23b42',va='top')
  fig.text(.875,yy,lab,fontsize=8.1,color='#263746',va='top',wrap=True)
  yy-=.065
 fig.text(.75,.255,'INTERPRETATION',fontsize=11,fontweight='bold',color=blue)
 interp='The footprint describes supplied polygon coverage only; no depth, duration, damage or event-time population is available. No school point intersects. Nearest-point distance is straight-line proximity, not safe access, campus impact or operating status.'
 fig.text(.75,.22,textwrap.fill(interp,width=43),fontsize=8.6,color='#263746',va='top',linespacing=1.3)
 fig.text(.05,.095,'*Estimate assumes uniform population within each census tract; it is not an observed impact count.',fontsize=8.2,color=red)
 fig.add_artist(plt.Line2D([.05,.95],[.065,.065],transform=fig.transFigure,color=line,lw=.7))
 fig.text(.05,.038,'RETROSPECTIVE SCREENING ONLY  •  Not a complete impact assessment or operational picture',fontsize=7.4,color=muted)
 fig.text(.95,.038,'Page 1',fontsize=7.4,color=muted,ha='right')
 pdf.savefig(fig,bbox_inches='tight');plt.close(fig)
 # Page 2
 fig=plt.figure(figsize=(11,8.5),facecolor='white')
 fig.text(.05,.955,'EVIDENCE, EXPOSURE SCREEN & LIMITATIONS',fontsize=16,fontweight='bold',color=blue)
 fig.text(.05,.916,'Observation period in gauge extract: 1 Aug–30 Nov 2021; plotted event window: 28 Aug–5 Sep.',fontsize=9.5,color=muted)
 fig.add_artist(plt.Line2D([.05,.95],[.895,.895],transform=fig.transFigure,color=line,lw=1))
 ax=fig.add_axes([.05,.62,.57,.25]);ax.imshow(gauge_img);ax.axis('off')
 fig.text(.65,.85,'GAUGE CONTEXT',fontsize=10.8,fontweight='bold',color=blue)
 gauge_text='The supplied daily series reports 317 cfs on 31 Aug, 13,800 cfs on 2 Sep (series maximum), and 1,850 cfs on 3 Sep. CSV lists agency_cd USGS and site_no 1576500; station coordinates, stage, datum and flood thresholds are not included. Discharge does not verify footprint or local inundation.'
 fig.text(.65,.815,textwrap.fill(gauge_text,width=42),fontsize=8.5,color='#263746',va='top',linespacing=1.3)
 fig.text(.05,.57,'TRACT-LEVEL AREA-WEIGHTED POPULATION SCREEN',fontsize=10.8,fontweight='bold',color=blue)
 ax=fig.add_axes([.05,.245,.55,.29]);ax.axis('off')
 table_data=[['2020 census tract','2020 pop.','Overlap km²','Estimated pop.*']]
 for _,r in ix.iterrows():table_data.append([r.NAMELSAD.replace('Census Tract ',''),f'{int(r["pop"]):,}',f'{r.overlap_km2:.3f}',f'{r.estimate:.0f}'])
 table_data.append(['TOTAL / union area','—',f'{ix.overlap_km2.sum():.3f}',f'{ix.estimate.sum():.0f}'])
 tab=ax.table(cellText=table_data,cellLoc='center',colWidths=[.36,.18,.20,.26],bbox=[0,0,1,1]);tab.auto_set_font_size(False);tab.set_fontsize(8)
 for (r,c),cell in tab.get_celld().items():
  cell.set_edgecolor('#c5d0d8');cell.set_linewidth(.5)
  if r==0:cell.set_facecolor(blue);cell.get_text().set_color('white');cell.get_text().set_weight('bold')
  elif r==len(table_data)-1:cell.set_facecolor('#edf3f7');cell.get_text().set_weight('bold')
  else:cell.set_facecolor('white')
 fig.text(.05,.215,'*2020 tract population × footprint-intersection area ÷ tract area; uniform within-tract distribution assumed.',fontsize=7.6,color=muted)
 fig.text(.65,.57,'DATA GAPS & USE LIMITS',fontsize=10.8,fontweight='bold',color=blue)
 gap='• Footprint source, derivation, resolution, exact timestamp, and observed-versus-modelled status undocumented.\n\n• No flood depth/duration, damage/loss, casualties, evacuation, road closure, shelter, or facility operating-status records.\n\n• Census totals (2020) and school points (2020–21) are not event-time measures.\n\n• Area-weighting can misallocate residents where density varies within tracts; it cannot identify who was exposed or harmed.\n\n• GIS checks: geometries valid; tract coverage fully contains footprint; no positive-area tract overlaps. Calculations use EPSG:26918.\n\n• Sources are the four supplied files only; not independently verified.'
 fig.text(.65,.535,gap,fontsize=8.25,color='#263746',va='top',linespacing=1.2)
 fig.text(.65,.19,'Use restriction: retrospective screening only; not navigation, evacuation, life-safety, or a complete incident record.',fontsize=8.2,color=red,va='top',wrap=True)
 fig.add_artist(plt.Line2D([.05,.95],[.065,.065],transform=fig.transFigure,color=line,lw=.7))
 fig.text(.05,.038,'Sources: supplied GeoPackages and daily gauge CSV  •  Detailed tract calculations: tract_exposure_screening.csv',fontsize=7.4,color=muted)
 fig.text(.95,.038,'Page 2',fontsize=7.4,color=muted,ha='right')
 pdf.savefig(fig,bbox_inches='tight');plt.close(fig)
print('PDF sitrep written',os.path.getsize(report))
# Produce companion plain-text/markdown brief
md='''# Retrospective internal situation report: Hurricane Ida flooding, Lancaster County, PA\n\n**Purpose:** Internal, retrospective screening from supplied files only. Not an operational update.\n\n## Assessment\nThe supplied 2021 Ida footprint has 29 polygons covering **0.798 km²** in central Lancaster County. It intersects **5** 2020 census tracts. Area-weighted allocation of tract population gives **~864 residents** within the mapped footprint, assuming uniform population across each tract. This is not a verified count of people flooded, present at the time, displaced, or harmed.\n\nThe 2020–21 school point inventory has **0 of 114** points within the footprint. The nearest is Burrowes Sch at **~498 m straight-line**; that does not establish campus impact, access, or operating status.\n\nThe supplied daily Conestoga gauge file reports 317 cfs on 31 Aug, **13,800 cfs on 2 Sep 2021** (the series maximum), and 1,850 cfs on 3 Sep. The gauge file has no station coordinates, stage, datum, or flood threshold, so discharge is context only and does not verify the flood polygons.\n\n## Tract screening (uniform-within-tract area allocation)\n\n| 2020 census tract | 2020 population | Footprint overlap (km²) | Estimated population* |\n|---|---:|---:|---:|\n'''
for _,r in ix.iterrows():md+=f"| {r.NAMELSAD} | {int(r['pop']):,} | {r.overlap_km2:.3f} | {r.estimate:.0f} |\n"
md+=f"| **Total / union area** | — | **{ix.overlap_km2.sum():.3f}** | **{ix.estimate.sum():.0f}** |\n\n*Estimate = 2020 tract population × intersected footprint area ÷ tract area. Uniform distribution is a simplifying assumption; results are screening estimates, not impact counts.\n\n## Data limitations and use\n- The footprint source, derivation, resolution, timestamp, and observed-versus-modelled status are undocumented.\n- No depth/duration, damage/loss, casualties, evacuation, road closure, shelter, or service-status records were provided.\n- Tract population is from 2020; schools are 2020–21 point locations, not event-time status.\n- Geometries were valid; footprint was fully inside tract coverage with no positive-area tract overlaps; computations used EPSG:26918.\n- Only supplied files were used and not independently verified. This product is not an operational map, life-safety assessment, or complete impact record.\n\n**Artifacts:** `ida_2021_lancaster_incident_map.png` and `.pdf`; this report `.pdf`; `tract_exposure_screening.csv`; gauge window chart `.png`.\n'''
open(os.path.join(W,'ida_2021_lancaster_situation_report.md'),'w').write(md)
