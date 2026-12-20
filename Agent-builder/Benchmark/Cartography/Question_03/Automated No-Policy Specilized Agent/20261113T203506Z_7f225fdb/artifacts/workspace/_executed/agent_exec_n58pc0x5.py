import os, geopandas as gpd, numpy as np, matplotlib.pyplot as plt, matplotlib as mpl
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, FancyBboxPatch
from matplotlib.lines import Line2D
from textwrap import wrap
base=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
pop=gpd.read_file(os.path.join(base,'nta_population_brooklyn.gpkg'))
park=gpd.read_file(os.path.join(base,'park_property_area_nta.gpkg'))
x=pop.merge(park[['nta2020','park_property_fraction','park_property_m2']],on='nta2020',validate='one_to_one')
assert len(x)==69 and x.age65_count_estimate.notna().sum()==55
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.titleweight':'bold','pdf.fonttype':42})
navy='#18324B'; blue='#2378A8'; green='#2F855A'; grey='#E7EBEF'; midgrey='#AAB4BE'; ink='#1C2A36'; light='#F3F6F8'; gold='#E8B04A'
# local display; GeoPandas corrects lon/lat aspect around mean latitude
figpath=os.path.join(w,'brooklyn_older_adults_parks_brief.pdf')
def map_base(ax):
 x.plot(ax=ax,color='#F7F8FA',edgecolor='#AEB8C2',linewidth=.38)
 ax.set_axis_off()
 ax.margins(.015)

def header(fig, kicker, title, subtitle, page):
 fig.text(.055,.955,kicker.upper(),color=blue,fontsize=8,fontweight='bold', va='top')
 fig.text(.055,.919,title,color=navy,fontsize=21,fontweight='bold',va='top')
 fig.text(.055,.875,subtitle,color='#516170',fontsize=9.1,va='top')
 fig.text(.945,.955,f'{page} / 2',ha='right',va='top',fontsize=8,color='#667785')
with PdfPages(figpath) as pdf:
 # PAGE 1
 fig=plt.figure(figsize=(11,8.5),facecolor='white')
 header(fig,'Brooklyn • neighborhood geography','Older-adult population & park-property footprint',
        'A neighborhood-scale snapshot: where older residents are concentrated, alongside the share of each NTA mapped as park property.',1)
 # map headers
 fig.text(.065,.825,'OLDER ADULTS (65+)',fontsize=11,fontweight='bold',color=navy)
 fig.text(.065,.798,'Estimated people per NTA • graduated circles scaled by area',fontsize=8,color='#5B6875')
 fig.text(.535,.825,'MAPPED PARK PROPERTY',fontsize=11,fontweight='bold',color=navy)
 fig.text(.535,.798,'Property area ÷ NTA area • choropleth, percent',fontsize=8,color='#5B6875')
 ax1=fig.add_axes([.055,.255,.43,.52]); map_base(ax1)
 # circle positions: representative point avoids offshore centroid
 pts=x.geometry.representative_point()
 valid=x.age65_count_estimate.notna()
 # explicit no-data NTA fill boundaries remain light gray
 for i in x.index[valid]:
  v=x.loc[i,'age65_count_estimate']; s=18 + 245*(v/16669.0)
  ax1.scatter(pts.loc[i].x,pts.loc[i].y,s=s,c=blue,edgecolors='white',linewidths=.65,alpha=.87,zorder=5)
 # park-property fraction classes, NTA order and missing distinction
 ax2=fig.add_axes([.515,.255,.43,.52]); map_base(ax2)
 edges=[0,.01,.05,.15,.50,1.000001]
 colors=['#F1F4F3','#DCEBE2','#B9D9C4','#82BB97','#428D62','#175A3A']
 vals=x.park_property_fraction.to_numpy()
 cats=np.digitize(vals,edges[1:-1],right=False)
 for cat,color in enumerate(colors):
  sub=x[cats==cat]
  if len(sub): sub.plot(ax=ax2,color=color,edgecolor='white',linewidth=.42)
 # outlines reset because blank map underneath; ordering okay
 # legend circles (circle size in points^2, thus display area encodes count)
 legax=fig.add_axes([.07,.165,.38,.065]); legax.axis('off')
 refs=[4000,10000,16000]; xpos=[.12,.38,.70]
 for v,xx in zip(refs,xpos):
  legax.scatter([xx],[.57],s=18+245*v/16669,c=blue,edgecolors='white',linewidth=.6)
  legax.text(xx,.06,f'{v:,}',ha='center',va='bottom',fontsize=7,color=ink)
 legax.text(.93,.48,'people',ha='right',fontsize=7,color='#596775')
 # park legend horizontal boxes
 lax=fig.add_axes([.535,.145,.42,.085]); lax.axis('off')
 labels=['0','<1','1–<5','5–<15','15–<50','≥50']
 for j,(c,l) in enumerate(zip(colors,labels)):
  xx=j/6
  lax.add_patch(plt.Rectangle((xx,.35),.145,.32,color=c,transform=lax.transAxes,clip_on=False))
  lax.text(xx+.072,.05,l+'%',ha='center',va='top',fontsize=7,color=ink,transform=lax.transAxes)
 # takeaways
 fig.add_artist(FancyBboxPatch((.055,.085),.89,.062,boxstyle='round,pad=.009,rounding_size=.008',transform=fig.transFigure,fc=light,ec='none'))
 fig.text(.071,.124,'READ TOGETHER',fontsize=7.5,fontweight='bold',color=blue,va='center')
 fig.text(.195,.124,'Older-adult counts cluster in several southern/eastern and southwestern NTAs; high park-property shares often mark park-dominated NTAs.',fontsize=8,color=ink,va='center')
 fig.text(.055,.052,'Population: 2020–2024 ACS 5-year tract estimates allocated to NYC 2020 NTAs; counts shown, no ACS margins of error propagated. Park layer: mapped property area, source date not supplied.',fontsize=6.7,color='#596775')
 fig.text(.055,.031,'Data are exploratory neighborhood summaries—not measures of proximity, entry, usable recreation area, or service adequacy. See page 2.',fontsize=6.7,color='#596775')
 pdf.savefig(fig,bbox_inches='tight'); plt.close(fig)
 # PAGE 2
 fig=plt.figure(figsize=(11,8.5),facecolor='white')
 header(fig,'Interpretation • measures • limits','Counts, shares, and land are different stories',
        'Use the maps to locate patterns for follow-up—not to rank neighborhood recreation access.',2)
 # left top section count bar table
 fig.text(.065,.824,'LARGEST ESTIMATED 65+ POPULATIONS',fontsize=11,fontweight='bold',color=navy)
 fig.text(.065,.798,'Five NTAs with the highest estimated counts; the last column is mapped property share, not access.',fontsize=8,color='#5B6875')
 tops=x.nlargest(5,'age65_count_estimate').sort_values('age65_count_estimate')
 ax=fig.add_axes([.075,.535,.53,.235]); ax.set_facecolor('white')
 names=[n.replace('Sheepshead Bay-Manhattan Beach-Gerritsen Beach','Sheepshead Bay / Manhattan Beach / Gerritsen Beach') for n in tops.ntaname]
 yy=np.arange(5)
 ax.barh(yy,tops.age65_count_estimate,color=blue,height=.62)
 ax.set_yticks(yy,names,fontsize=7.7,color=ink)
 ax.set_xlim(0,19000); ax.set_xticks([0,5000,10000,15000]); ax.set_xticklabels(['0','5k','10k','15k'],fontsize=7,color='#667785')
 ax.grid(axis='x',color='#E4E9ED',linewidth=.7); ax.set_axisbelow(True)
 ax.spines[['top','right','left']].set_visible(False); ax.spines['bottom'].set_color('#C7D0D7'); ax.tick_params(axis='y',length=0)
 for yi,(_,r) in enumerate(tops.iterrows()):
  ax.text(r.age65_count_estimate+300,yi,f"{int(r.age65_count_estimate):,}",va='center',fontsize=7.5,color=navy,fontweight='bold')
 # right compact data highlights
 fig.add_artist(FancyBboxPatch((.675,.535),.27,.235,boxstyle='round,pad=.014,rounding_size=.01',transform=fig.transFigure,fc=light,ec='none'))
 fig.text(.697,.737,'A DIFFERENT DENOMINATOR',fontsize=8,fontweight='bold',color=blue)
 fig.text(.697,.702,'15.5%',fontsize=22,fontweight='bold',color=navy)
 fig.text(.697,.675,'of estimated Brooklyn residents are 65+\n(406,596 of 2,631,580; NTA estimates summed).',fontsize=7.6,color=ink,linespacing=1.4)
 fig.text(.697,.621,'Highest local 65+ shares:',fontsize=7.6,fontweight='bold',color=ink)
 fig.text(.697,.596,'Spring Creek–Starrett City  29.0%\nConey Island–Sea Gate  27.9%\nBrighton Beach  27.7%',fontsize=7.4,color=ink,linespacing=1.45)
 # key interpretation rows
 fig.text(.065,.487,'WHAT THE GEOGRAPHY SUGGESTS',fontsize=11,fontweight='bold',color=navy)
 notes=[
 ('Counts vs share','Bay Ridge, Bensonhurst and Canarsie lead in estimated 65+ counts; a count highlights the number of people. Spring Creek–Starrett City and Brighton Beach stand out more by the older-adult share of the local population. These answer different planning questions.'),
 ('Park-property pattern','The mapped fraction is highly uneven: 4 NTAs have 0% mapped property; 14 are below 1%; 8 are at least 20%. Very high fractions often occur where a large park occupies much of an NTA (for example, Prospect Park NTA ~93.7%). A high fraction can reflect park-dominated geography, not abundant nearby facilities for residents.'),
 ('Do not read as access','Property area is not the same as public, open, usable recreation space. The layer does not establish ownership/access rules, entrances, hours, condition, amenities, safety, route distance, street barriers, transit, or whether space serves older adults. It is not a walking-access or equity measure.')]
y=.456
for title,body in notes:
 fig.text(.075,y,title,fontsize=8.6,fontweight='bold',color=blue,va='top')
 fig.text(.235,y,body,fontsize=8.1,color=ink,va='top',linespacing=1.35,wrap=True)
 y-=.105
# boxed source/method note
fig.add_artist(FancyBboxPatch((.055,.075),.89,.105,boxstyle='round,pad=.012,rounding_size=.008',transform=fig.transFigure,fc='#F5F7F9',ec='#E1E6EA',lw=.6))
fig.text(.073,.157,'DATA & METHOD',fontsize=7.7,fontweight='bold',color=navy,va='top')
fig.text(.073,.137,'Population source metadata: U.S. Census Bureau 2020–2024 ACS 5-year tract estimates; NYC DCP 2020 NTA boundaries and tract-to-NTA assignment. Not official NTA ACS estimates; ACS sampling MOEs not propagated; values are exploratory. Park layer supplies park_property_m2 and park_property_fraction; its own field note says property area is not independently confirmed accessible park space. Fourteen NTAs have null 65+ counts (rendered as no data, not zero).',fontsize=7,color='#435260',va='top',wrap=True,linespacing=1.3)
fig.text(.055,.045,'Next step for an access assessment: validate publicly accessible sites, then estimate entrances and network-based travel time with barriers, amenities, and older-adult population at a fit-for-purpose scale.',fontsize=7.2,color='#596775',va='center')
pdf.savefig(fig,bbox_inches='tight'); plt.close(fig)
print(figpath,os.path.getsize(figpath))