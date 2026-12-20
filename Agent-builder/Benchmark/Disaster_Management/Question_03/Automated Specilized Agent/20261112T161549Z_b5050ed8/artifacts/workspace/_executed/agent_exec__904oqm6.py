import os,textwrap,matplotlib.pyplot as plt,matplotlib.image as mpimg,pandas as pd,geopandas as gpd
from matplotlib.backends.backend_pdf import PdfPages
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR'];blue='#17324d';muted='#536779';line='#c8d3db';red='#73343b'
map_img=mpimg.imread(os.path.join(W,'ida_2021_lancaster_incident_map.png'));gauge_img=mpimg.imread(os.path.join(W,'ida_2021_lancaster_gauge_window.png'))
tract=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs(26918);foot=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918);fu=foot.geometry.union_all();tract['pop']=pd.to_numeric(tract.P1_001N);tract['overlap_km2']=tract.geometry.intersection(fu).area/1e6;tract['estimate']=tract.pop*tract.geometry.intersection(fu).area/tract.area;ix=tract[tract.overlap_km2>0].sort_values('estimate',ascending=False)
report=os.path.join(W,'ida_2021_lancaster_situation_report.pdf')
with PdfPages(report) as pdf:
 fig=plt.figure(figsize=(11,8.5),facecolor='white')
 fig.text(.05,.955,'RETROSPECTIVE INTERNAL SITUATION REPORT',fontsize=17,fontweight='bold',color=blue)
 fig.text(.05,.916,'Hurricane Ida flooding  |  Lancaster County, Pennsylvania  |  Supplied project data only',fontsize=10,color=muted)
 fig.add_artist(plt.Line2D([.05,.95],[.895,.895],transform=fig.transFigure,color=line,lw=1))
 ax=fig.add_axes([.035,.175,.69,.69]);ax.imshow(map_img);ax.axis('off')
 fig.text(.75,.85,'SITUATION ASSESSMENT',fontsize=11,fontweight='bold',color=blue)
 summary='The supplied Ida footprint comprises 29 polygons (0.798 km²) in central Lancaster County and intersects five 2020 census tracts. An area-weighted allocation of tract population yields about 864 residents spatially allocated inside the mapped footprint. This is a screening estimate—not a verified count of people flooded, present, displaced, or harmed.'
 fig.text(.75,.81,textwrap.fill(summary,width=42),fontsize=9.0,color='#263746',va='top',linespacing=1.3)
 fig.text(.75,.575,'KEY INDICATORS',fontsize=11,fontweight='bold',color=blue)
 items=['~864 residents: area-weighted estimate*','0 / 114 school points inside footprint','Nearest school point: Burrowes Sch (~498 m straight-line)','Gauge-file maximum: 13,800 cfs on 2 Sep 2021']
 y=.535
 for s in items:
  fig.text(.75,y,'• '+textwrap.fill(s,width=42),fontsize=8.5,color='#263746',va='top',linespacing=1.2);y-=.058
 fig.text(.75,.285,'INTERPRETATION',fontsize=11,fontweight='bold',color=blue)
 interp='The footprint describes supplied polygon coverage only; depth, duration, damage and event-time population are unavailable. Nearest-school distance is proximity, not campus impact, access, or operating status.'
 fig.text(.75,.25,textwrap.fill(interp,width=42),fontsize=8.5,color='#263746',va='top',linespacing=1.25)
 fig.text(.05,.095,'*Assumes uniform population within each census tract; not an observed impact count.',fontsize=8.2,color=red)
 fig.add_artist(plt.Line2D([.05,.95],[.065,.065],transform=fig.transFigure,color=line,lw=.7))
 fig.text(.05,.038,'RETROSPECTIVE SCREENING ONLY  •  Not a complete impact assessment or operational picture',fontsize=7.4,color=muted);fig.text(.95,.038,'Page 1',fontsize=7.4,color=muted,ha='right')
 pdf.savefig(fig,bbox_inches='tight');plt.close(fig)
 fig=plt.figure(figsize=(11,8.5),facecolor='white')
 fig.text(.05,.955,'EVIDENCE, EXPOSURE SCREEN & LIMITATIONS',fontsize=16,fontweight='bold',color=blue)
 fig.text(.05,.916,'Gauge extract: 1 Aug–30 Nov 2021; plotted event window: 28 Aug–5 Sep.',fontsize=9.5,color=muted)
 fig.add_artist(plt.Line2D([.05,.95],[.895,.895],transform=fig.transFigure,color=line,lw=1))
 ax=fig.add_axes([.05,.62,.57,.25]);ax.imshow(gauge_img);ax.axis('off')
 fig.text(.65,.85,'GAUGE CONTEXT',fontsize=10.8,fontweight='bold',color=blue)
 gt='The provided daily series reports 317 cfs on 31 Aug, 13,800 cfs on 2 Sep (series maximum), and 1,850 cfs on 3 Sep. CSV lists agency_cd USGS and site_no 1576500; station coordinates, stage, datum and flood thresholds are not included. Discharge does not verify the footprint or local inundation.'
 fig.text(.65,.815,textwrap.fill(gt,width=42),fontsize=8.3,color='#263746',va='top',linespacing=1.25)
 fig.text(.05,.57,'TRACT-LEVEL AREA-WEIGHTED POPULATION SCREEN',fontsize=10.8,fontweight='bold',color=blue)
 ax=fig.add_axes([.05,.245,.55,.29]);ax.axis('off')
 data=[['2020 census tract','2020 pop.','Overlap km²','Estimated pop.*']]
 for _,r in ix.iterrows():data.append([r.NAMELSAD.replace('Census Tract ',''),f'{int(r["pop"]):,}',f'{r.overlap_km2:.3f}',f'{r.estimate:.0f}'])
 data.append(['TOTAL / union area','—',f'{ix.overlap_km2.sum():.3f}',f'{ix.estimate.sum():.0f}'])
 tab=ax.table(cellText=data,cellLoc='center',colWidths=[.36,.18,.20,.26],bbox=[0,0,1,1]);tab.auto_set_font_size(False);tab.set_fontsize(8)
 for (r,c),cell in tab.get_celld().items():
  cell.set_edgecolor('#c5d0d8');cell.set_linewidth(.5)
  if r==0:cell.set_facecolor(blue);cell.get_text().set_color('white');cell.get_text().set_weight('bold')
  elif r==len(data)-1:cell.set_facecolor('#edf3f7');cell.get_text().set_weight('bold')
  else:cell.set_facecolor('white')
 fig.text(.05,.215,'*2020 tract population × footprint-intersection area ÷ tract area; uniform within-tract distribution assumed.',fontsize=7.6,color=muted)
 fig.text(.65,.57,'DATA GAPS & USE LIMITS',fontsize=10.8,fontweight='bold',color=blue)
 gap='• Footprint source, derivation, resolution, timestamp, and observed-versus-modelled status undocumented.\n\n• No depth/duration, damage/loss, casualties, evacuation, road closure, shelter, or facility operating-status records.\n\n• Census totals (2020) and school points (2020–21) are not event-time measures.\n\n• Area-weighting can misallocate residents where density varies within tracts; it cannot identify who was exposed or harmed.\n\n• Geometries valid; tract coverage contains footprint; no positive-area tract overlaps. Calculations use EPSG:26918.\n\n• Only supplied files used; not independently verified.'
 fig.text(.65,.535,gap,fontsize=8.0,color='#263746',va='top',linespacing=1.15)
 fig.text(.65,.19,'Use restriction: retrospective screening only; not navigation, evacuation, life-safety, or a complete incident record.',fontsize=8.1,color=red,va='top',wrap=True)
 fig.add_artist(plt.Line2D([.05,.95],[.065,.065],transform=fig.transFigure,color=line,lw=.7));fig.text(.05,.038,'Sources: supplied GeoPackages and daily gauge CSV  •  Calculations: tract_exposure_screening.csv',fontsize=7.4,color=muted);fig.text(.95,.038,'Page 2',fontsize=7.4,color=muted,ha='right')
 pdf.savefig(fig,bbox_inches='tight');plt.close(fig)
print('written pdf',os.path.getsize(report))