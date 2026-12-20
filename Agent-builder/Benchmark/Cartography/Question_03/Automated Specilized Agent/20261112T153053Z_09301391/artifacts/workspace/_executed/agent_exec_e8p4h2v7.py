import os, geopandas as gpd, numpy as np, pandas as pd, matplotlib.pyplot as plt, matplotlib as mpl
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib import colors
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase.pdfmetrics import stringWidth
from PIL import Image

WS=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
PDF=os.path.join(WS,'brooklyn_older_adults_park_property_brief.pdf')
# Read and filter exact support
pop=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
park_all=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
park=park_all.loc[park_all.borocode.astype(str)=='3'].copy()
assert len(pop)==69 and len(park)==69 and set(pop.nta2020)==set(park.nta2020)
# join only attributes; use population geometry as common NTA geometry
j=pop.merge(park[['nta2020','park_property_fraction','park_property_m2']],on='nta2020',validate='one_to_one')
j=j.to_crs('EPSG:2263')
# Quantiles among strictly positive valid values; zeros and missing are separate states
pvals=j.loc[j.age65_count_estimate.notna() & (j.age65_count_estimate>0),'age65_count_estimate']
kvals=j.loc[j.park_property_fraction>0,'park_property_fraction']
p_edges=np.quantile(pvals,[.2,.4,.6,.8]).tolist()
k_edges=np.quantile(kvals,[.2,.4,.6,.8]).tolist()
# class codes zero=0, positive=1..5, missing=6
j['age_cls']=np.nan
j.loc[j.age65_count_estimate.eq(0),'age_cls']=0
for i,v in enumerate(j.age65_count_estimate.values):
 if pd.notna(v) and v>0: j.loc[j.index[j.age65_count_estimate.eq(v)][0],'age_cls']=1+np.searchsorted(p_edges,v,side='left')
j['park_cls']=np.where(j.park_property_fraction.eq(0),0,1+np.searchsorted(k_edges,j.park_property_fraction.values,side='left'))
# (Map values unique by row; assignment above uses unique NTA key.)
# palettes
pop_colors=['#d9dee2','#fff2cf','#ffe0a2','#f8bc68','#e9914c','#b85a3b']
park_colors=['#d9dee2','#e9f3ee','#c8e0d5','#98c8b6','#5caa99','#287c79']
no_data='#eef0f2'; edge='#ffffff'; outline='#3d4a53'; water='#eff3f4'
ext=j.total_bounds; dx=ext[2]-ext[0]; dy=ext[3]-ext[1]; pad=max(dx,dy)*0.045
xlim=(ext[0]-pad,ext[2]+pad); ylim=(ext[1]-pad,ext[3]+pad)

def render_map(field, palette, filename, missing=False):
 fig,ax=plt.subplots(figsize=(5.25,4.15),dpi=240)
 fig.patch.set_facecolor('#f7f8f6'); ax.set_facecolor(water)
 # draw each category, light boundaries retain small NTA detail
 if field=='age_cls':
  for cls in range(6):
   q=j[j.age_cls==cls]
   if len(q): q.plot(ax=ax,color=palette[cls],edgecolor=edge,linewidth=.45,zorder=2)
  q=j[j.age_cls.isna()]
  if len(q): q.plot(ax=ax,color=no_data,edgecolor='#aab2b9',linewidth=.45,hatch='///',zorder=2)
 else:
  for cls in range(6):
   q=j[j.park_cls==cls]
   if len(q): q.plot(ax=ax,color=palette[cls],edgecolor=edge,linewidth=.45,zorder=2)
 # outline of borough assembled from the same NTAs
 j.geometry.boundary.plot(ax=ax,color=outline,linewidth=.75,zorder=3)
 ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect('equal'); ax.axis('off')
 ax.annotate('N',xy=(.955,.94),xytext=(.955,.86),xycoords='axes fraction',textcoords='axes fraction',
             ha='center',va='center',fontsize=8,color='#43515a',fontweight='bold',
             arrowprops=dict(arrowstyle='-|>',color='#43515a',lw=.8))
 fig.subplots_adjust(left=.01,right=.99,top=.99,bottom=.01)
 fig.savefig(filename,dpi=240,bbox_inches='tight',pad_inches=.025,facecolor=fig.get_facecolor())
 plt.close(fig)

map1=os.path.join(WS,'brooklyn_older_adult_count_map.png')
map2=os.path.join(WS,'brooklyn_park_property_share_map.png')
render_map('age_cls',pop_colors,map1)
render_map('park_cls',park_colors,map2)

# Color / typography helpers
PAGE_W,PAGE_H=landscape(letter)
BG=colors.HexColor('#F7F8F6'); INK=colors.HexColor('#17272E'); MUTED=colors.HexColor('#58666D')
TEAL=colors.HexColor('#236B6D'); PALE=colors.HexColor('#E9EFED'); LINE=colors.HexColor('#D5DEDB')
ORANGE=colors.HexColor('#B85A3B'); LIGHT=colors.white
c=canvas.Canvas(PDF,pagesize=(PAGE_W,PAGE_H),pageCompression=1)
c.setTitle('Brooklyn older-adult population and mapped park-property coverage')
c.setAuthor('Cartographic brief')
styles={
 'body':ParagraphStyle('body',fontName='Helvetica',fontSize=8.5,leading=11.1,textColor=INK,spaceAfter=0),
 'small':ParagraphStyle('small',fontName='Helvetica',fontSize=7.15,leading=9.1,textColor=MUTED),
 'tiny':ParagraphStyle('tiny',fontName='Helvetica',fontSize=6.3,leading=8.0,textColor=MUTED),
 'bodybold':ParagraphStyle('bodybold',fontName='Helvetica-Bold',fontSize=8.5,leading=11.1,textColor=INK),
}
def para(text,x,top,w,style='body'):
 p=Paragraph(text,styles[style]); ww,hh=p.wrap(w,500); p.drawOn(c,x,top-hh); return top-hh

def rect(x,y,w,h,fill,stroke=None,r=9):
 c.setFillColor(fill); c.setStrokeColor(stroke if stroke else fill); c.roundRect(x,y,w,h,r,fill=1,stroke=bool(stroke))
def label(text,x,y,color=TEAL,size=8):
 c.setFillColor(color); c.setFont('Helvetica-Bold',size); c.drawString(x,y,text.upper())
def footer(page):
 c.setStrokeColor(LINE); c.setLineWidth(.6); c.line(28,25,PAGE_W-28,25)
 c.setFont('Helvetica',7); c.setFillColor(MUTED); c.drawString(30,13,'Brooklyn · 2020 NTAs · interpret mapped property as inventory, not access')
 c.drawRightString(PAGE_W-30,13,f'{page} / 2')

def legend_item(x,y,color,labeltxt,w=86, hatch=False):
 c.setFillColor(colors.HexColor(color)); c.setStrokeColor(colors.HexColor('#BFC8CA')); c.rect(x,y-2,9,9,fill=1,stroke=1)
 if hatch:
  c.saveState(); c.setStrokeColor(colors.HexColor('#8A949A')); c.setLineWidth(.4); c.line(x,y-2,x+9,y+7); c.line(x,y+2,x+4,y+7); c.restoreState()
 c.setFillColor(INK); c.setFont('Helvetica',6.55); c.drawString(x+13,y,labeltxt)

# PAGE 1
c.setFillColor(BG); c.rect(0,0,PAGE_W,PAGE_H,fill=1,stroke=0)
label('Brooklyn  /  two-page map brief',30,584,size=8.2)
c.setFillColor(INK); c.setFont('Helvetica-Bold',23); c.drawString(30,553,'Older adults & mapped park property')
c.setFillColor(MUTED); c.setFont('Helvetica',9.3); c.drawString(30,535,'Where residents age 65+ are counted—and where mapped park property occupies neighborhood area')
# common note pill
rect(30,500,PAGE_W-60,23,PALE,None,7)
c.setFillColor(TEAL); c.setFont('Helvetica-Bold',7.4); c.drawString(41,508,'READ AS TWO SEPARATE MEASURES:')
c.setFillColor(INK); c.setFont('Helvetica',7.4); c.drawString(174,508,'older-adult counts are totals; park-property share is area composition—not a public-recreation access score.')
# panel headings
label('01  Older-adult population',30,478,color=ORANGE,size=8.1)
c.setFillColor(MUTED); c.setFont('Helvetica',7.4); c.drawString(30,466,'Estimated residents age 65+ per NTA · ACS 2020–24 5-year')
label('02  Mapped park-property coverage',405,478,color=TEAL,size=8.1)
c.setFillColor(MUTED); c.setFont('Helvetica',7.4); c.drawString(405,466,'Reported park-property share of each NTA area · percent')
# map panels fit
c.drawImage(map1,27,177,width=358,height=282,preserveAspectRatio=True,anchor='c',mask='auto')
c.drawImage(map2,402,177,width=358,height=282,preserveAspectRatio=True,anchor='c',mask='auto')
# legends two rows per panel
# left, 4 items then 3
legend_item(34,163,pop_colors[0],'0',w=80)
legend_item(120,163,pop_colors[1],'1–4.7k',w=80)
legend_item(208,163,pop_colors[2],'>4.7–6.2k',w=80)
legend_item(295,163,pop_colors[3],'>6.2–7.7k',w=80)
legend_item(34,148,pop_colors[4],'>7.7–9.1k',w=90)
legend_item(145,148,pop_colors[5],'>9.1k',w=78)
legend_item(230,148,no_data,'No estimate',hatch=True)
legend_item(409,163,park_colors[0],'0%',w=100)
legend_item(523,163,park_colors[1],'>0–1.33%',w=100)
legend_item(640,163,park_colors[2],'>1.33–2.60%',w=100)
legend_item(409,148,park_colors[3],'>2.60–4.79%',w=100)
legend_item(523,148,park_colors[4],'>4.79–9.85%',w=100)
legend_item(640,148,park_colors[5],'>9.85–95.38%',w=110)
# notes below maps
para('<b>Counts:</b> total age-65+ estimates per NTA, not a rate. Large polygons can draw the eye; area shading does not show within-NTA distribution.',30,134,350,'tiny')
para('<b>Property share:</b> supplied area fraction is mapped as reported. High values identify park-dominated NTAs, not the share of nearby residents served.',405,134,350,'tiny')
# quantile transparency line
c.setFillColor(MUTED); c.setFont('Helvetica',6.55)
c.drawString(30,51,'Classing: 5 equal-count classes among positive observations; zeros are separate. Count classes use 54 positive NTAs; 14 count no-estimates are hatched.')
c.drawString(30,40,'Park classes use 65 positive NTAs; 4 zero-share NTAs are separate. Quantiles are relative ranks within Brooklyn, not policy cutoffs. Sources and limits on page 2.')
footer(1); c.showPage()

# PAGE 2
c.setFillColor(BG); c.rect(0,0,PAGE_W,PAGE_H,fill=1,stroke=0)
label('Interpretation  /  evidence and limits',30,584,size=8.2)
c.setFillColor(INK); c.setFont('Helvetica-Bold',21); c.drawString(30,553,'What the patterns do—and do not—say')
c.setFillColor(MUTED); c.setFont('Helvetica',9); c.drawString(30,535,'NTA-level totals and property area can locate places for closer study; they cannot establish who can reach or use recreation space.')
# Two top cards
leftx,leftw=30,355; rightx,rightw=407,355
rect(leftx,287,leftw,229,colors.white,LINE,8)
rect(rightx,287,rightw,229,colors.white,LINE,8)
label('Geographic read',leftx+16,495,color=ORANGE,size=8.1)
para('<b>Largest 65+ counts among estimated NTAs:</b>',leftx+16,479,leftw-32,'body')
# mini list with two columns label/value, gentle row separators
rows=[('Bay Ridge','16,669'),('Bensonhurst','15,843'),('Canarsie','15,681'),('Sheepshead Bay–Manhattan Beach–Gerritsen Beach','15,522'),('Coney Island–Sea Gate','15,214')]
y=452
for name,val in rows:
 c.setStrokeColor(colors.HexColor('#E6EBE8')); c.setLineWidth(.4); c.line(leftx+16,y-4,leftx+leftw-16,y-4)
 c.setFont('Helvetica',7.8); c.setFillColor(INK)
 # abbreviated long name to protect readability
 disp='Sheepshead Bay–Manhattan Beach–Gerritsen Beach' if name.startswith('Sheepshead') else name
 c.drawString(leftx+16,y+2,disp)
 c.setFont('Helvetica-Bold',8.1); c.drawRightString(leftx+leftw-16,y+2,val)
 y-=21
para('Counts concentrate in several southern/eastern and southwestern NTAs. They measure total estimated residents age 65+, so they do not rank the older-adult <i>share</i> or individual risk.',leftx+16,344,leftw-32,'small')
label('Property-area highs',rightx+16,495,color=TEAL,size=8.1)
para('The highest mapped fractions are in NTAs named for parks: <b>Calvert Vaux Park 95.4%</b>, <b>Prospect Park 93.7%</b>, and <b>Dyker Beach Park 91.0%</b>. These values describe how much of each unit is mapped as park property—not service reach.',rightx+16,479,rightw-32,'body')
# two compact contrasts
c.setFillColor(colors.HexColor('#F0F5F2')); c.roundRect(rightx+14,348,rightw-28,73,6,fill=1,stroke=0)
label('Neighborhood contrast',rightx+25,405,color=TEAL,size=7.2)
para('<b>Bensonhurst:</b> 15,843 estimated residents age 65+; 0.6% mapped property share.<br/><b>Coney Island–Sea Gate:</b> 15,214; 24.1% share.',rightx+25,392,rightw-50,'small')
para('These are area-based co-locations, not evidence that the same residents can reach, enter, or use those properties.',rightx+16,337,rightw-32,'small')
# lower panels: access and source/method
rect(30,89,355,179,colors.HexColor('#F1F3F4'),None,8)
rect(407,89,355,179,colors.HexColor('#F1F3F4'),None,8)
label('Why this is not an access measure',46,247,color=INK,size=8.1)
access_items=[
 ('01','<b>Area ≠ service:</b> no population-weighted buffers, network distance, travel time, entrances, barriers, crossings, slope, transit, or mobility needs.'),
 ('02','<b>Property ≠ usable public recreation:</b> access status, opening hours, facilities, condition, capacity, closures, and permitted uses are not confirmed.'),
 ('03','<b>Uneven geography:</b> park-special NTAs and differently sized units can dominate area shares; within-NTA proximity and distribution are hidden.'),
 ('04','<b>No behavior or causation:</b> no visitation, household-level use, or health outcomes; spatial overlap does not show use or effect.')]
y=228
for n,t in access_items:
 c.setFillColor(TEAL); c.setFont('Helvetica-Bold',7.4); c.drawString(47,y,n)
 end=para(t,68,y+2,300,'tiny'); y=end-7
label('Data, support & method',423,247,color=INK,size=8.1)
para('<b>People:</b> U.S. Census Bureau, ACS 2020–24 5-year tract estimates, age 65+; assigned from 2024 tracts to NYC DCP 2020 NTAs using the supplied official equivalency. These are exploratory NTA aggregates, not official ACS NTA estimates. ACS margins of error were not propagated. <b>55/69</b> NTAs have counts; 14 are no-estimate, not zero (source rule: fewer than 100 estimated residents or incomplete age bins).',423,231,323,'tiny')
para('<b>Park property:</b> supplied NYC Open Data-derived NTA aggregate (`park_property_fraction`); interpreted and mapped as a percentage, with the supplied fraction retained. Raw property geometries were not available here for independent overlay audit; the source semantics explicitly do not confirm accessible park space.',423,166,323,'tiny')
para('<b>Map method:</b> paired EPSG:2263 choropleths on matched 2020 Brooklyn NTAs. Five equal-count classes among positive values; zero and missing shown separately. Thresholds are rank breaks, not standards. No estimate and zero are not conflated.',423,119,323,'tiny')
# source links in bottom margin above footer
c.setFillColor(MUTED); c.setFont('Helvetica',6.2)
c.drawString(30,70,'Sources: Census ACS 2024 ACS5 API · NYC Open Data Parks Properties (9nt8-h7nd) · NYC DCP 2020 NTA boundaries (hm78-6dwm).')
c.linkURL('https://api.census.gov/data/2024/acs/acs5',(30,67,166,79),relative=0)
c.linkURL('https://data.cityofnewyork.us/d/9nt8-h7nd',(166,67,363,79),relative=0)
c.linkURL('https://data.cityofnewyork.us/d/hm78-6dwm',(363,67,555,79),relative=0)
c.drawString(30,58,'Data notes: supplied metadata at nta_population_brooklyn.gpkg.metadata.json. Prepared park summary provided as park_property_area_nta.gpkg; property date/accessibility not independently established.')
footer(2); c.showPage(); c.save()
print('PDF',PDF,os.path.getsize(PDF))
print('maps',[(os.path.basename(x),os.path.getsize(x)) for x in [map1,map2]])
print('count quantile edges',p_edges,'park edges',k_edges)
print('pages data: 55 estimates, 14 no estimate, 1 zero count; park 4 zero, 65 positive')