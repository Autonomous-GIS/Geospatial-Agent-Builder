import os,sys,ctypes
ctypes.CDLL(os.path.join(sys.prefix,'lib','libstdc++.so.6'),mode=ctypes.RTLD_GLOBAL)
import matplotlib.pyplot as plt, fitz, glob
w=os.environ['AGENT_WORKSPACE']; p=glob.glob(os.path.join(w,'_executed','agent_exec_n58pc0x5.py'))[0]; lines=open(p).read().splitlines()
for i in list(range(104,109))+list(range(109,115)): lines[i]=' '+lines[i]
src='\n'.join(lines)+'\n'
src=src.replace('with PdfPages(figpath) as pdf:', '''class PDFCollector:
 def __init__(self,path): self.path=path; self.pages=[]
 def __enter__(self): return self
 def savefig(self,fig,**kwargs):
  q=os.path.join(w,f'_brief_page_{len(self.pages)+1}.pdf'); fig.savefig(q,bbox_inches=None); self.pages.append(q)
 def __exit__(self,*args):
  out=fitz.open()
  for q in self.pages:
   part=fitz.open(q); out.insert_pdf(part); part.close()
  out.save(self.path); out.close()
  for q in self.pages: os.remove(q)
with PDFCollector(figpath) as pdf:''')
src=src.replace("fig.text(.065,.798,'Estimated people per NTA • graduated circles scaled by area',fontsize=8,color='#5B6875')","fig.text(.065,.798,'Circle area = people • gray = no estimate',fontsize=8,color='#5B6875')")
src=src.replace("valid=x.age65_count_estimate.notna()","valid=x.age65_count_estimate.notna()\n x.loc[~valid].plot(ax=ax1,color='#D9DEE3',edgecolor='#AEB8C2',linewidth=.38)")
src=src.replace("v=x.loc[i,'age65_count_estimate']; s=18 + 245*(v/16669.0)\n  ax1.scatter(pts.loc[i].x,pts.loc[i].y,s=s,c=blue,edgecolors='white',linewidths=.65,alpha=.87,zorder=5)","v=x.loc[i,'age65_count_estimate']; s=245*(v/16669.0) if v>0 else 12\n  ax1.scatter(pts.loc[i].x,pts.loc[i].y,s=s,facecolors=(blue if v>0 else 'white'),edgecolors=('white' if v>0 else blue),linewidths=.75,alpha=.9,zorder=5)")
src=src.replace("s=18+245*v/16669,c=blue","s=245*v/16669,c=blue")
src=src.replace("ax=fig.add_axes([.075,.535,.53,.235]); ax.set_facecolor('white')","ax=fig.add_axes([.34,.535,.29,.235]); ax.set_facecolor('white')")
src=src.replace("Sheepshead Bay / Manhattan Beach / Gerritsen Beach","Sheepshead Bay / Manhattan Beach /\\nGerritsen Beach")
src=src.replace("fig.text(.697,.675,'of estimated Brooklyn residents are 65+\\n(406,596 of 2,631,580; NTA estimates summed).',fontsize=7.6,color=ink,linespacing=1.4)","fig.text(.697,.652,'of estimated Brooklyn residents are 65+\\n(406,596 of 2,631,580; NTA estimates summed).',fontsize=7.6,color=ink,linespacing=1.4)")
src=src.replace("fig.text(.697,.621,'Highest local 65+ shares:'","fig.text(.697,.613,'Highest local 65+ shares:',va='top'")
src=src.replace("fig.text(.697,.596,'Spring Creek–Starrett City  29.0%\\nConey Island–Sea Gate  27.9%\\nBrighton Beach  27.7%',fontsize=7.4,color=ink,linespacing=1.45)","fig.text(.697,.585,'Spring Creek–Starrett City  29.0%\\nConey Island–Sea Gate  27.9%\\nBrighton Beach  27.7%',fontsize=7.4,color=ink,linespacing=1.45,va='top')")
src=src.replace(" # takeaways"," for v,xx in zip(refs,xpos): fig.text(.07+.38*xx,.171,f'{v:,}',ha='center',va='top',fontsize=7,color=ink)\n fig.add_artist(plt.Circle((.07+.38*.88,.202),.0025,transform=fig.transFigure,fc='white',ec=blue,lw=.7))\n fig.text(.07+.38*.88,.171,'0',ha='center',va='top',fontsize=7,color=ink)\n for j,lbl in enumerate(labels): fig.text(.535+.42*(j/6+.072),.19,lbl+'%',ha='center',va='top',fontsize=7,color=ink)\n # takeaways")
exec(compile(src,p,'exec'))
d=fitz.open(os.path.join(w,'brooklyn_older_adults_parks_brief.pdf')); assert len(d)==2
for i,pg in enumerate(d): pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(os.path.join(w,f'brief_page_{i+1}.png'))
print('created',os.path.getsize(os.path.join(w,'brooklyn_older_adults_parks_brief.pdf')))