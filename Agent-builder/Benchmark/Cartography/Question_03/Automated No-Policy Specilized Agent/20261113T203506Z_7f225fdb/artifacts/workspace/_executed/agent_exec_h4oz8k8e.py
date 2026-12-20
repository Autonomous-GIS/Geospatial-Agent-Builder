import fitz,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'brooklyn_older_adults_parks_brief.pdf'); d=fitz.open(p); print(d[0].get_text())