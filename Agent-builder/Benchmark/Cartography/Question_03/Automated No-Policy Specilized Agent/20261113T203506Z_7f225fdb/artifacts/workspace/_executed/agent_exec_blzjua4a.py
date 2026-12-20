import fitz,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'brooklyn_older_adults_parks_brief.pdf'); d=fitz.open(p); print('pages',len(d),'sizes',[tuple(pg.rect) for pg in d]);
for i,pg in enumerate(d):
 pix=pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False); out=os.path.join(os.environ['AGENT_WORKSPACE'],f'brief_page_{i+1}.png'); pix.save(out); print(out, len(pg.get_text()), pg.get_text()[:170].replace('\n',' | '))