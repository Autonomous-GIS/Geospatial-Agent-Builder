import os,sys,glob,fitz
os.environ['LD_LIBRARY_PATH']=os.path.join(sys.prefix,'lib')+':'+os.environ.get('LD_LIBRARY_PATH','')
w=os.environ['AGENT_WORKSPACE']; p=glob.glob(os.path.join(w,'_executed','agent_exec_n58pc0x5.py'))[0]; src=open(p).read()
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
exec(compile(src,p,'exec'))
d=fitz.open(os.path.join(w,'brooklyn_older_adults_parks_brief.pdf')); print('pages',len(d),'text',[len(pg.get_text()) for pg in d])
for i,pg in enumerate(d): pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(os.path.join(w,f'brief_page_{i+1}.png'))