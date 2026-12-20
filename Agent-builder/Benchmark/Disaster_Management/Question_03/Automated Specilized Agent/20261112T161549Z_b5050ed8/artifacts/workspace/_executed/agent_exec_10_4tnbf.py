import os
os.environ['PROJ_DATA']='/usr/share/proj'; os.environ['PROJ_LIB']='/usr/share/proj'
import geopandas as gpd, pandas as pd, numpy as np, matplotlib.pyplot as plt, matplotlib.patches as mpatches
from matplotlib.lines import Line2D
from pyproj import datadir
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from shapely.ops import unary_union
import warnings
warnings.filterwarnings('ignore')
datadir.set_data_dir('/usr/share/proj')
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
foot=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918)
tract=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs(26918)
sch=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg')).to_crs(26918)
fu=foot.geometry.union_all(); tr_union=tract.geometry.union_all()
tract['pop2020']=pd.to_numeric(tract.P1_001N)
tract['tract_area_km2']=tract.area/1e6
tract['footprint_km2']=tract.geometry.intersection(fu).area/1e6
tract['fraction']=tract.footprint_km2/tract.tract_area_km2
tract['estimated_pop']=tract.pop2020*tract.fraction
inter=tract[tract.footprint_km2>0].sort_values('estimated_pop',ascending=False).copy()
school_hit=sch.geometry.intersects(fu)
nearest_i=sch.geometry.distance(fu).idxmin(); nearest_dist=sch.geometry.distance(fu).min(); nearest_name=sch.loc[nearest_i,'NAME']
# bins and colors for estimated population by tract
colors_by=['#f6c85f','#ef8a47','#cd3f3e']
def tract_color(v):
 if v<=0: return '#e7edf2'
 if v<=50: return colors_by[0]
 if v<=150: return colors_by[1]
 return colors_by[2]
tract['mapcolor']=tract.estimated_pop.map(tract_color)
fig=plt.figure(figsize=(13.4,8.5),facecolor='white')
fig.text(.06,.955,'HURRICANE IDA (2021)  |  LANCASTER COUNTY, PENNSYLVANIA',fontsize=17,fontweight='bold',color='#17324d')
fig.text(.06,.922,'RETROSPECTIVE INTERNAL INCIDENT MAP  •  Screening from supplied footprint and supporting files',fontsize=10.5,color='#536779')
ax1=fig.add_axes([.055,.18,.48,.68]); ax2=fig.add_axes([.56,.18,.39,.68])
# county context
tract.plot(ax=ax1,color='#e7edf2',edgecolor='white',linewidth=.35)
tract[tract.footprint_km2>0].plot(ax=ax1,color=tract.loc[tract.footprint_km2>0,'mapcolor'],edgecolor='#425466',linewidth=.6)
foot.plot(ax=ax1,color='#c92f3d',edgecolor='#7f1720',linewidth=.35,alpha=.92,zorder=5)
sch.plot(ax=ax1,color='#2b6f9c',markersize=8,marker='^',edgecolor='white',linewidth=.25,zorder=4)
ax1.set_title('County context  |  116 census tracts',loc='left',fontsize=11,fontweight='bold',color='#17324d',pad=8)
ax1.set_aspect('equal'); ax1.set_axis_off()
# counties locator; manually bounds
minx,miny,maxx,maxy=tract.total_bounds
ax1.set_xlim(minx-2500,maxx+2500); ax1.set_ylim(miny-2500,maxy+2500)
# zoom extent
fx0,fy0,fx1,fy1=foot.total_bounds
padx=1050; pady=750
ax2.set_xlim(fx0-padx,fx1+padx); ax2.set_ylim(fy0-pady,fy1+pady)
local=tract.cx[fx0-padx:fx1+padx, fy0-pady:fy1+pady]
local.plot(ax=ax2,color='#e7edf2',edgecolor='white',linewidth=.5)
local[local.footprint_km2>0].plot(ax=ax2,color=local.loc[local.footprint_km2>0,'mapcolor'],edgecolor='#425466',linewidth=.65)
foot.plot(ax=ax2,color='#c92f3d',edgecolor='#7f1720',linewidth=.45,alpha=.93,zorder=5)
sch.plot(ax=ax2,color='#2b6f9c',markersize=19,marker='^',edgecolor='white',linewidth=.4,zorder=4)
ax2.set_title('Footprint detail  |  central Lancaster County',loc='left',fontsize=11,fontweight='bold',color='#17324d',pad=8)
ax2.set_aspect('equal'); ax2.set_axis_off()
# scale bar inset
x0,x1=ax2.get_xlim(); y0,y1=ax2.get_ylim(); bar=1000
bx=x0+0.10*(x1-x0); by=y0+0.055*(y1-y0)
ax2.plot([bx,bx+bar],[by,by],color='#17324d',lw=2.4,zorder=8)
ax2.plot([bx,bx],[by-45,by+45],color='#17324d',lw=1.5,zorder=8);ax2.plot([bx+bar,bx+bar],[by-45,by+45],color='#17324d',lw=1.5,zorder=8)
ax2.text(bx+bar/2,by+100,'1 km',ha='center',va='bottom',fontsize=8,color='#17324d',fontweight='bold')
# inset legends
handles=[mpatches.Patch(facecolor='#e7edf2',edgecolor='#8897a5',label='No footprint overlap (not absence of impact)'),
         mpatches.Patch(facecolor=colors_by[0],label='≤50 estimated residents'),
         mpatches.Patch(facecolor=colors_by[1],label='51–150 estimated residents'),
         mpatches.Patch(facecolor=colors_by[2],label='>150 estimated residents'),
         mpatches.Patch(facecolor='#c92f3d',edgecolor='#7f1720',label='Provided Ida footprint (29 polygons)'),
         Line2D([0],[0],marker='^',color='w',markerfacecolor='#2b6f9c',markeredgecolor='white',markersize=8,label='School point (2020–21 inventory)')]
fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.07,.08),ncol=2,frameon=False,fontsize=8.5,handlelength=1.5,columnspacing=1.5)
fig.text(.56,.105,'Footprint area: 0.798 km²   |   5 tracts intersected   |   ~864 area-weighted residents*',fontsize=9.3,fontweight='bold',color='#17324d')
fig.text(.56,.076,'No school point intersects; nearest listed point: Burrowes Sch, ~0.50 km straight-line.',fontsize=8.4,color='#536779')
fig.text(.06,.025,'*Screening estimate assumes uniform population within each tract; it is not a count of people inundated or harmed. Footprint source, method, timestamp and observed/modelled status are undocumented. Not for operational use.',fontsize=8.1,color='#73343b')
fig.text(.94,.025,'CRS: NAD83 / UTM zone 18N (EPSG:26918)  •  Sources: supplied project files',fontsize=7.2,color='#536779',ha='right')
map_png=os.path.join(W,'ida_2021_lancaster_incident_map.png'); map_pdf=os.path.join(W,'ida_2021_lancaster_incident_map.pdf')
fig.savefig(map_png,dpi=220,bbox_inches='tight'); fig.savefig(map_pdf,bbox_inches='tight'); plt.close(fig)
# Gauge chart
q=pd.read_csv(os.path.join(D,'conestoga_gauge_daily_2021.csv'),parse_dates=['date'])
window=q[(q.date>='2021-08-28')&(q.date<='2021-09-05')]
fig,ax=plt.subplots(figsize=(7.5,2.5))
ax.plot(window.date,window.discharge_cfs,color='#246b8e',marker='o',lw=2,ms=4)
ax.axvline(pd.Timestamp('2021-09-02'),color='#c92f3d',ls='--',lw=1)
ax.annotate('13,800 cfs\n2 Sep 2021',xy=(pd.Timestamp('2021-09-02'),13800),xytext=(25,2),textcoords='offset points',fontsize=8,color='#8b2530',ha='left',va='bottom',arrowprops={'arrowstyle':'-','color':'#8b2530'})
ax.set_ylabel('Daily discharge (cfs)\n(as supplied)',fontsize=8); ax.set_title('Provided Conestoga daily gauge series | 28 Aug–5 Sep 2021',loc='left',fontsize=10,fontweight='bold')
ax.grid(axis='y',alpha=.22); ax.spines[['top','right']].set_visible(False); fig.autofmt_xdate(rotation=0); fig.tight_layout()
gauge_png=os.path.join(W,'ida_2021_lancaster_gauge_window.png');fig.savefig(gauge_png,dpi=170,bbox_inches='tight');plt.close(fig)
# detailed table data
inter['estimated_population_round']=inter.estimated_pop.round().astype(int)
inter[['GEOID','NAMELSAD','pop2020','tract_area_km2','footprint_km2','fraction','estimated_pop']].to_csv(os.path.join(W,'tract_exposure_screening.csv'),index=False)
# Situation report PDF
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='Title2',parent=styles['Title'],fontName='Helvetica-Bold',fontSize=17,leading=20,textColor=HexColor('#17324d'),spaceAfter=3))
styles.add(ParagraphStyle(name='Deck',parent=styles['Normal'],fontSize=9.2,leading=12,textColor=HexColor('#536779'),spaceAfter=9))
styles.add(ParagraphStyle(name='Section2',parent=styles['Heading2'],fontSize=11,leading=13,textColor=HexColor('#17324d'),spaceBefore=8,spaceAfter=4))
styles.add(ParagraphStyle(name='Body2',parent=styles['BodyText'],fontSize=8.6,leading=11.2,spaceAfter=4))
styles.add(ParagraphStyle(name='Small2',parent=styles['BodyText'],fontSize=7.2,leading=9,textColor=HexColor('#536779'),spaceAfter=3))
styles.add(ParagraphStyle(name='Alert',parent=styles['BodyText'],fontSize=8.5,leading=11,textColor=HexColor('#73343b'),backColor=HexColor('#f9eeee'),borderPadding=6,spaceBefore=4,spaceAfter=6))
pdf_path=os.path.join(W,'ida_2021_lancaster_situation_report.pdf')
doc=SimpleDocTemplate(pdf_path,pagesize=letter,rightMargin=.52*inch,leftMargin=.52*inch,topMargin=.42*inch,bottomMargin=.45*inch,title='Retrospective Internal Situation Report - 2021 Hurricane Ida, Lancaster County')
story=[]
story += [Paragraph('RETROSPECTIVE INTERNAL SITUATION REPORT',styles['Title2']),Paragraph('Hurricane Ida flooding | Lancaster County, Pennsylvania | Based on supplied project datasets; not an operational incident update',styles['Deck'])]
# compact summary callout table
summary=Paragraph('<b>Assessment.</b> The supplied Ida footprint comprises 29 polygons (0.798 km²) in central Lancaster County and intersects five 2020 census tracts. An area-weighted allocation of tract population gives approximately <b>864 residents</b> within the mapped footprint. This is a screening estimate, not a verified count of people flooded, present, displaced, or harmed.',styles['Body2'])
story.append(Table([[summary]],colWidths=[7.45*inch],style=TableStyle([('BACKGROUND',(0,0),(-1,-1),HexColor('#edf3f7')),('BOX',(0,0),(-1,-1),.6,HexColor('#9aafbd')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),4)])))
story.append(Spacer(1,6))
metrics=[['Mapped footprint','Tract population screen','Schools in footprint','Gauge-file maximum'],['0.798 km²; 29 polygons','~864 residents; 5 tracts','0 / 114 points','13,800 cfs; 2 Sep 2021']]
t=Table(metrics,colWidths=[1.86*inch]*4,rowHeights=[.25*inch,.36*inch])
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#17324d')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,0),7.4),('BACKGROUND',(0,1),(-1,1),HexColor('#f2f5f7')),('TEXTCOLOR',(0,1),(-1,1),HexColor('#17324d')),('FONTNAME',(0,1),(-1,1),'Helvetica-Bold'),('FONTSIZE',(0,1),(-1,1),9),('ALIGN',(0,0),(-1,-1),'CENTER'),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('GRID',(0,0),(-1,-1),.35,HexColor('#c5d0d8'))]))
story += [Spacer(1,6),t,Paragraph('Incident map and spatial situation',styles['Section2'])]
story.append(Image(map_png,width=7.45*inch,height=4.73*inch))
story.append(Paragraph('<b>Interpretation.</b> The footprint identifies where the supplied polygons lie, not flood depth, duration, cause, or verified damage. No 2020–21 school point falls inside the footprint; the nearest inventory point is Burrowes Sch at approximately 498 m straight-line. This proximity is not evidence of access, service availability, campus impact, or safety.',styles['Body2']))
story.append(Paragraph('<b>Gauge context.</b> The provided daily series rises from 317 cfs on 31 Aug to a series maximum of 13,800 cfs on 2 Sep, then 1,850 cfs on 3 Sep. The CSV supplies no station coordinates, stage, flood threshold, or datum. These discharge values are contextual observations only and do not validate the mapped footprint or establish local inundation.',styles['Body2']))
story.append(PageBreak())
story.append(Paragraph('DETAIL, EVIDENCE & LIMITATIONS',styles['Title2']))
story.append(Paragraph('Purpose: retrospective screening for internal review. Spatial support is Lancaster County census tracts, with a supplied local flood-footprint layer.',styles['Deck']))
story.append(Image(gauge_png,width=6.8*inch,height=2.27*inch))
story.append(Paragraph('Population allocation by intersected tract',styles['Section2']))
tdata=[['2020 census tract','Population','Overlap (km²)','Estimated population*']]
for _,r in inter.iterrows():
 tdata.append([r.NAMELSAD.replace('Census Tract ',''),f"{int(r.pop2020):,}",f"{r.footprint_km2:.3f}",f"{r.estimated_pop:.0f}"])
tdata.append(['TOTAL / unique footprint','—',f'{inter.footprint_km2.sum():.3f}',f'{inter.estimated_pop.sum():.0f}'])
t=Table(tdata,colWidths=[2.28*inch,1.12*inch,1.25*inch,1.8*inch],repeatRows=1)
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#17324d')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,0),8),('FONTNAME',(0,1),(-1,-1),'Helvetica'),('FONTSIZE',(0,1),(-1,-1),8),('BACKGROUND',(0,-1),(-1,-1),HexColor('#edf3f7')),('FONTNAME',(0,-1),(-1,-1),'Helvetica-Bold'),('ALIGN',(1,1),(-1,-1),'RIGHT'),('GRID',(0,0),(-1,-1),.35,HexColor('#c5d0d8')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
story.append(t)
story.append(Paragraph('*Estimate = 2020 tract population × footprint-intersection area ÷ tract land area. Assumes uniform population distribution within each tract; rounding may cause small differences. 2020 population is not event-time presence.',styles['Small2']))
story.append(Paragraph('Source inventory and validation',styles['Section2']))
items=[
'<b>Inputs:</b> ida_2021_lancaster_footprint.gpkg (29 polygons; gridcode=1; EPSG:4326); lancaster_2020_population_tracts.gpkg (116 tracts; P1_001N; EPSG:4269); schools_lancaster_2021.gpkg (114 points; 2020–21; EPSG:4269); conestoga_gauge_daily_2021.csv (122 daily records, 1 Aug–30 Nov 2021; agency field USGS; site_no recorded as 1576500). Source lineage and independent verification were unavailable.',
'<b>Method/checks:</b> layers transformed to NAD83 / UTM zone 18N (EPSG:26918); all supplied geometries valid; census tracts had no positive-area overlaps; the footprint was fully covered by tract geometry. The daily gauge series has no missing calendar days over its supplied span. Footprint polygon area is unioned before allocation; unique tract intersections avoid double counting.',
'<b>Critical uncertainties:</b> The footprint source, derivation, resolution, exact observation time, and observed-versus-modelled status are not documented. No flood depth, duration, damage/loss reports, casualties, evacuations, road closures, shelter/response status, or facility operating status were provided. Area weighting can misallocate population where density varies within tracts and cannot indicate who was exposed or harmed.',
'<b>Use restriction:</b> This is a retrospective screening product—not a complete incident record, loss assessment, risk forecast, evacuation/access analysis, or current operational picture. Do not use for navigation or life-safety decisions.'
]
for item in items: story.append(Paragraph('• '+item,styles['Body2']))
story.append(Spacer(1,3))
story.append(Paragraph('Files created: incident map PNG/PDF, this report PDF, and tract_exposure_screening.csv. All calculations derive only from the supplied project files.',styles['Small2']))
def footer(canvas,doc):
 canvas.saveState(); canvas.setStrokeColor(HexColor('#ccd5db')); canvas.line(.52*inch,.34*inch,7.98*inch,.34*inch)
 canvas.setFont('Helvetica',7);canvas.setFillColor(HexColor('#657786'));canvas.drawString(.52*inch,.20*inch,'RETROSPECTIVE INTERNAL  •  Supplied data only  •  Not for operational use')
 canvas.drawRightString(7.98*inch,.20*inch,f'Page {doc.page}')
 canvas.restoreState()
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print('created',[(f,os.path.getsize(os.path.join(W,f))) for f in ['ida_2021_lancaster_incident_map.png','ida_2021_lancaster_incident_map.pdf','ida_2021_lancaster_situation_report.pdf','ida_2021_lancaster_gauge_window.png','tract_exposure_screening.csv']])
