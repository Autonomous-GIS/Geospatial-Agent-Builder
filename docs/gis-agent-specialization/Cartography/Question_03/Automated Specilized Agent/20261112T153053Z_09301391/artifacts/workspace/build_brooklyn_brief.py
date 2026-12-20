import os, geopandas as gpd, numpy as np, pandas as pd, matplotlib.pyplot as plt, matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages
from textwrap import wrap
WS=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
PDF=os.path.join(WS,'brooklyn_older_adults_park_property_brief.pdf')
pop=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
parks=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
parks=parks[parks.borocode.astype(str)=='3'].copy()
assert len(pop)==69 and len(parks)==69 and set(pop.nta2020)==set(parks.nta2020)
j=pop.merge(parks[['nta2020','park_property_fraction','park_property_m2']],on='nta2020',validate='one_to_one').to_crs('EPSG:2263')
valid_age=j.age65_count_estimate.notna(); pos_age=j.loc[valid_age & j.age65_count_estimate.gt(0),'age65_count_estimate']; pos_park=j.loc[j.park_property_fraction.gt(0),'park_property_fraction']
p_edges=np.quantile(pos_age,[.2,.4,.6,.8]); k_edges=np.quantile(pos_park,[.2,.4,.6,.8])
age_cls=np.full(len(j),-1,dtype=int); vals=j.age65_count_estimate.to_numpy(); age_cls[np.isfinite(vals)&(vals==0)]=0; m=np.isfinite(vals)&(vals>0); age_cls[m]=1+np.searchsorted(p_edges,vals[m],side='left')
pvals=j.park_property_fraction.to_numpy(); park_cls=np.where(pvals==0,0,1+np.searchsorted(k_edges,pvals,side='left'))
j['age_cls']=age_cls; j['park_cls']=park_cls
pop_colors=['#d9dee2','#fff2cf','#ffe0a2','#f8bc68','#e9914c','#b85a3b']; park_colors=['#d9dee2','#e9f3ee','#c8e0d5','#98c8b6','#5caa99','#287c79']
no_data='#eef0f2'; edge='#ffffff'; outline='#3d4a53'; water='#eff3f4'
# map image rendering
ext=j.total_bounds; pad=max(ext[2]-ext[0],ext[3]-ext[1])*.045; xlim=(ext[0]-pad,ext[2]+pad); ylim=(ext[1]-pad,ext[3]+pad)
def make_map(kind,path):
 fig,ax=plt.subplots(figsize=(5.2,4.05),dpi=240); fig.patch.set_facecolor('#f7f8f6'); ax.set_facecolor(water)
 if kind=='age':
  for cls in range(6):
   q=j[j.age_cls==cls]
   if len(q): q.plot(ax=ax,color=pop_colors[cls],edgecolor=edge,linewidth=.48,zorder=2)
  q=j[j.age_cls==-1]
  if len(q): q.plot(ax=ax,color=no_data,edgecolor='#aab2b9',linewidth=.5,hatch='///',zorder=2)
 else:
  for cls in range(6):
   q=j[j.park_cls==cls]
   if len(q): q.plot(ax=ax,color=park_colors[cls],edgecolor=edge,linewidth=.48,zorder=2)
 j.geometry.boundary.plot(ax=ax,color=outline,linewidth=.72,zorder=3)
 ax.set_xlim(xlim); ax.set_ylim(ylim); ax.set_aspect('equal'); ax.axis('off')
 ax.annotate('N',xy=(.96,.94),xytext=(.96,.85),xycoords='axes fraction',textcoords='axes fraction',ha='center',va='center',fontsize=8,color='#43515a',fontweight='bold',arrowprops=dict(arrowstyle='-|>',color='#43515a',lw=.8))
 fig.subplots_adjust(left=.005,right=.995,top=.995,bottom=.005)
 fig.savefig(path,dpi=240,bbox_inches='tight',pad_inches=.02,facecolor=fig.get_facecolor()); plt.close(fig)
map1=os.path.join(WS,'brooklyn_older_adult_count_map.png'); map2=os.path.join(WS,'brooklyn_park_property_share_map.png')
make_map('age',map1); make_map('park',map2)
# page drawing utilities
BG='#F7F8F6'; INK='#17272E'; MUTED='#58666D'; TEAL='#236B6D'; PALE='#E9EFED'; LINE='#D5DEDB'; ORANGE='#B85A3B'; WHITE='#FFFFFF'
def setup_page():
 fig=plt.figure(figsize=(11,8.5),facecolor=BG); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,1); ax.set_ylim(0,1); ax.axis('off'); return fig,ax
def box(ax,x,y,w,h,fc,ec=None,rad=.012,lw=.7):
 p=patches.FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0.005,rounding_size={rad}',facecolor=fc,edgecolor=ec or fc,linewidth=lw,transform=ax.transAxes,zorder=0); ax.add_patch(p)
def text(ax,x,y,s,size=8,color=INK,weight='normal',ha='left',va='top',**kwargs):
 return ax.text(x,y,s,transform=ax.transAxes,fontsize=size,color=color,fontweight=weight,ha=ha,va=va,wrap=True,family='DejaVu Sans',**kwargs)
def wrapped(ax,x,y,w,s,size=8,color=INK,weight='normal',lineheight=1.35):
 # Calculate approximate character capacity in normalized figure width
 maxchars=max(20,int(w*11*72/(size*.53)))
 lines=[]
 for para in s.split('\n'):
  lines.extend(wrap(para,width=maxchars,break_long_words=False,break_on_hyphens=False) or [''])
 return text(ax,x,y,'\n'.join(lines),size,color,weight,va='top',linespacing=lineheight)
def swatch(ax,x,y,col,labeltxt,fs=6.5):
 ax.add_patch(patches.Rectangle((x,y-.012),.014,.014,transform=ax.transAxes,facecolor=col,edgecolor='#AAB4B6',lw=.5))
 text(ax,x+.019,y,labeltxt,fs,INK,va='center')
def footer(ax,page):
 ax.plot([.035,.965],[.047,.047],transform=ax.transAxes,color=LINE,lw=.7)
 text(ax,.038,.033,'Brooklyn · 2020 NTAs · mapped property is an inventory, not access',6.4,MUTED,va='center')
 text(ax,.962,.033,f'{page} / 2',6.4,MUTED,ha='right',va='center')

with PdfPages(PDF) as pdf:
 # PAGE ONE
 fig,ax=setup_page()
 text(ax,.038,.958,'BROOKLYN  /  TWO-PAGE MAP BRIEF',8,TEAL,'bold')
 text(ax,.038,.923,'Older adults & mapped park property',23,INK,'bold')
 text(ax,.038,.886,'Where residents age 65+ are counted—and where mapped park property occupies neighborhood area',9,MUTED)
 box(ax,.035,.817,.93,.043,PALE)
 text(ax,.05,.838,'READ AS TWO SEPARATE MEASURES:',7.2,TEAL,'bold',va='center')
 text(ax,.255,.838,'older-adult counts are totals; park-property share is area composition—not a public-recreation access score.',7.1,INK,va='center')
 text(ax,.04,.789,'01  OLDER-ADULT POPULATION',8.2,ORANGE,'bold')
 text(ax,.04,.766,'Estimated residents age 65+ per NTA · ACS 2020–24 5-year',7.3,MUTED)
 text(ax,.516,.789,'02  MAPPED PARK-PROPERTY COVERAGE',8.2,TEAL,'bold')
 text(ax,.516,.766,'Reported park-property share of each NTA area · percent',7.3,MUTED)
 im1=plt.imread(map1); im2=plt.imread(map2)
 ax.imshow(im1,extent=[.026,.488,.295,.75],transform=ax.transAxes,aspect='auto',zorder=1)
 ax.imshow(im2,extent=[.512,.974,.295,.75],transform=ax.transAxes,aspect='auto',zorder=1)
 # 2 row legends, sizes and labels
 left_leg=[(pop_colors[0],'0'),(pop_colors[1],'1–4.7k'),(pop_colors[2],'>4.7–6.2k'),(pop_colors[3],'>6.2–7.7k'),(pop_colors[4],'>7.7–9.1k'),(pop_colors[5],'>9.1–16.7k')]
 for i,(co,lab) in enumerate(left_leg):
  row=i//3; col=i%3; swatch(ax,.043+col*.148,.277-row*.027,co,lab,6.35)
 swatch(ax,.043,.223,no_data,'No estimate',6.35)
 # overprint diagonal on no-data legend
 ax.plot([.043,.057],[.211,.225],transform=ax.transAxes,color='#89949a',lw=.45)
 right_leg=[(park_colors[0],'0%'),(park_colors[1],'>0–1.33%'),(park_colors[2],'>1.33–2.60%'),(park_colors[3],'>2.60–4.79%'),(park_colors[4],'>4.79–9.85%'),(park_colors[5],'>9.85–95.38%')]
 for i,(co,lab) in enumerate(right_leg):
  row=i//3; col=i%3; swatch(ax,.526+col*.148,.277-row*.027,co,lab,6.35)
 wrapped(ax,.04,.202,.435,'Counts are totals, not rates. Large polygons can draw the eye; shading does not show within-NTA distribution.',6.45,MUTED)
 wrapped(ax,.516,.202,.435,'High values identify park-dominated NTAs, not the share of nearby residents served. Mapped property is not verified access.',6.45,MUTED)
 text(ax,.04,.104,'CLASSING  ·  Five equal-count classes among positive observations; zeros shown separately.',6.45,MUTED,'bold')
 text(ax,.04,.087,'Count: 54 positive NTAs; 14 no-estimates hatched. Park fraction: 65 positive NTAs; 4 zero-share NTAs shown separately.',6.25,MUTED)
 text(ax,.04,.069,'Quantile breaks are relative ranks within Brooklyn, not policy thresholds. Sources and limitations on page 2.',6.25,MUTED)
 footer(ax,1); pdf.savefig(fig,bbox_inches=None); fig.savefig(os.path.join(WS,'brooklyn_brief_page1.png'),dpi=180,facecolor=BG); plt.close(fig)
 # PAGE TWO
 fig,ax=setup_page()
 text(ax,.038,.958,'INTERPRETATION  /  EVIDENCE AND LIMITS',8,TEAL,'bold')
 text(ax,.038,.923,'What the patterns do—and do not—say',21,INK,'bold')
 text(ax,.038,.886,'NTA-level totals and property area can locate places for closer study; they cannot establish who can reach or use recreation space.',8.7,MUTED)
 # upper cards
 box(ax,.035,.535,.45,.29,WHITE,LINE)
 box(ax,.515,.535,.45,.29,WHITE,LINE)
 text(ax,.052,.801,'GEOGRAPHIC READ',8,ORANGE,'bold')
 text(ax,.052,.769,'Largest estimated 65+ counts',9,INK,'bold')
 rows=[('Bay Ridge','16,669'),('Bensonhurst','15,843'),('Canarsie','15,681'),('Sheepshead Bay–Manhattan Beach–Gerritsen Beach','15,522'),('Coney Island–Sea Gate','15,214')]
 yy=.738
 for nm,val in rows:
  text(ax,.053,yy,nm,7.4,INK,va='center')
  text(ax,.465,yy,val,7.6,INK,'bold',ha='right',va='center')
  ax.plot([.053,.466],[yy-.014,yy-.014],transform=ax.transAxes,color='#E6EBE8',lw=.45)
  yy-=.032
 wrapped(ax,.053,.565,.405,'Counts are totals, not the older-adult share or individual risk. Several of the largest totals fall in southern/eastern and southwestern NTAs.',6.7,MUTED)
 text(ax,.532,.801,'PROPERTY-AREA HIGHS',8,TEAL,'bold')
 wrapped(ax,.532,.77,.405,'The highest mapped fractions are in park-named units: Calvert Vaux Park 95.4%; Prospect Park 93.7%; Dyker Beach Park 91.0%. These describe park-property composition of the NTA—not service reach.',7.35,INK)
 box(ax,.532,.604,.416,.071,'#F0F5F2')
 text(ax,.546,.660,'NEIGHBORHOOD CONTRAST',6.6,TEAL,'bold')
 text(ax,.546,.639,'Bensonhurst: 15,843 age-65+; 0.6% mapped property.',6.8,INK)
 text(ax,.546,.619,'Coney Island–Sea Gate: 15,214; 24.1% mapped property.',6.8,INK)
 wrapped(ax,.532,.585,.405,'These are area-based co-locations, not evidence that the same residents can reach, enter, or use those properties.',6.65,MUTED)
 # lower cards
 box(ax,.035,.128,.45,.365,'#F1F3F4')
 box(ax,.515,.128,.45,.365,'#F1F3F4')
 text(ax,.052,.469,'WHY THIS IS NOT AN ACCESS MEASURE',8,INK,'bold')
 access=[
  ('01','Area ≠ service: no population-weighted buffers, network distance, travel time, entrances, barriers, crossings, slope, transit, or mobility needs.'),
  ('02','Property ≠ usable public recreation: access status, opening hours, facilities, condition, capacity, closures, and permitted uses are not confirmed.'),
  ('03','Uneven geography: park-special NTAs and differently sized units can dominate area shares; within-NTA proximity and distribution are hidden.'),
  ('04','No behavior or causation: no visitation, household-level use, or health outcomes; spatial overlap does not show use or effect.')]
 yy=.437
 for num,body in access:
  text(ax,.053,yy,num,7.1,TEAL,'bold')
  wrapped(ax,.083,yy,.383,body,6.65,INK)
  yy-=.075
 text(ax,.532,.469,'DATA, SUPPORT & METHOD',8,INK,'bold')
 wrapped(ax,.532,.441,.414,'PEOPLE · U.S. Census Bureau, ACS 2020–24 5-year tract estimates, age 65+; assigned from 2024 tracts to NYC DCP 2020 NTAs using the supplied official equivalency. Exploratory NTA aggregates, not official ACS NTA estimates; ACS margins of error not propagated. 55/69 NTAs have estimates; 14 are no-estimate, not zero (source rule: <100 estimated residents or incomplete age bins).',6.15,INK)
 wrapped(ax,.532,.333,.414,'PARK PROPERTY · Supplied NYC Open Data-derived NTA aggregate (park_property_fraction), mapped as reported. Raw property geometries were not available for independent overlay audit; source semantics do not confirm accessible recreation space.',6.15,INK)
 wrapped(ax,.532,.258,.414,'MAP METHOD · Paired EPSG:2263 choropleths on matched 2020 Brooklyn NTAs. Five equal-count classes among positive values; zeros and missing shown separately. Class thresholds are ranks, not standards.',6.15,INK)
 text(ax,.038,.098,'SOURCE IDS (as listed in supplied metadata)  ·  Census ACS 2024 ACS5 API  |  NYC Open Data 9nt8-h7nd  |  NYC DCP 2020 NTA boundaries (hm78-6dwm)',6.1,MUTED)
 text(ax,.038,.079,'Supplied metadata: nta_population_brooklyn.gpkg.metadata.json. Prepared park summary: park_property_area_nta.gpkg; property date/accessibility not independently established.',5.8,MUTED)
 footer(ax,2); pdf.savefig(fig,bbox_inches=None); fig.savefig(os.path.join(WS,'brooklyn_brief_page2.png'),dpi=180,facecolor=BG); plt.close(fig)
print('created',PDF,os.path.getsize(PDF),'bytes')
print('map images',os.path.getsize(map1),os.path.getsize(map2))
print('class breaks:', [round(float(x),1) for x in p_edges], [round(float(x*100),2) for x in k_edges])
print('count categories',pd.Series(age_cls).value_counts().sort_index().to_dict(),'park categories',pd.Series(park_cls).value_counts().sort_index().to_dict())