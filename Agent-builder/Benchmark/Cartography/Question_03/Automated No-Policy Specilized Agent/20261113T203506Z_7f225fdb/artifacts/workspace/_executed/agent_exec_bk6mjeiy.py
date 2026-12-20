import os,sys,ctypes,glob,fitz
ctypes.CDLL(os.path.join(sys.prefix,'lib','libstdc++.so.6'),mode=ctypes.RTLD_GLOBAL)
import matplotlib.pyplot as plt
w=os.environ['AGENT_WORKSPACE']; p=glob.glob(os.path.join(w,'_executed','agent_exec_n58pc0x5.py'))[0]; lines=open(p).read().splitlines()
# Bring second-page statements currently at module indentation into active PdfPages context
for i in list(range(104,109))+list(range(109,115)): lines[i]=' '+lines[i]
src='\n'.join(lines)+'\n'
src=src.replace('with PdfPages(figpath) as pdf:', '''class PDFCollector:
 def __init__(self,path): self.path=path; self.pages=[]
 def __enter__(self): return self
 def savefig(self,fig,**kwargs):
  q=os.path.join(w,f'_brief_page_{len(self.pages)+1}.pdf'); fig.savefig(q,**kwargs); self.pages.append(q)
 def __exit__(self,*args):
  out=fitz.open()
  for q in self.pages:
   part=fitz.open(q); out.insert_pdf(part); part.close()
  out.save(self.path); out.close()
  for q in self.pages: os.remove(q)
with PDFCollector(figpath) as pdf:''')
src=src.replace("legax.scatter([xx],[.57],s=18+245*v/16669,c=blue,edgecolors='white',linewidth=.6)","legax.scatter([xx],[.57],s=18+245*v/16669,c=blue,edgecolors='white',linewidth=.6,transform=legax.transAxes)")
src=src.replace("legax.text(xx,.06,f'{v:,}',ha='center',va='bottom',fontsize=7,color=ink)","legax.text(xx,.06,f'{v:,}',ha='center',va='bottom',fontsize=7,color=ink,transform=legax.transAxes)")
src=src.replace("legax.text(.93,.48,'people',ha='right',fontsize=7,color='#596775')","legax.text(.93,.48,'people',ha='right',fontsize=7,color='#596775',transform=legax.transAxes)")
src=src.replace("ax=fig.add_axes([.075,.535,.53,.235]); ax.set_facecolor('white')","ax=fig.add_axes([.29,.535,.34,.235]); ax.set_facecolor('white')")
src=src.replace("fig.text(.697,.675,'of estimated Brooklyn residents are 65+\\n(406,596 of 2,631,580; NTA estimates summed).',fontsize=7.6,color=ink,linespacing=1.4)","fig.text(.697,.652,'of estimated Brooklyn residents are 65+\\n(406,596 of 2,631,580; NTA estimates summed).',fontsize=7.6,color=ink,linespacing=1.4)")
src=src.replace("fig.text(.697,.621,'Highest local 65+ shares:'","fig.text(.697,.600,'Highest local 65+ shares:'")
src=src.replace("fig.text(.697,.596,'Spring Creek–Starrett City","fig.text(.697,.574,'Spring Creek–Starrett City")
exec(compile(src,p,'exec'))
d=fitz.open(os.path.join(w,'brooklyn_older_adults_parks_brief.pdf')); print('pages',len(d),'dimensions',[tuple(pg.rect) for pg in d])
for i,pg in enumerate(d):
 out=os.path.join(w,f'brief_page_{i+1}.png'); pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(out); print(i+1,len(pg.get_text()),out)