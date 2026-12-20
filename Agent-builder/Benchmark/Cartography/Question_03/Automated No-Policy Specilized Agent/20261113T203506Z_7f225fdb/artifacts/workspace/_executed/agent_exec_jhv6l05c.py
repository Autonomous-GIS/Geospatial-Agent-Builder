import re,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'brooklyn_older_adults_parks_brief.pdf'); b=open(p,'rb').read();
for m in re.finditer(rb'/Type /Pages',b): print(b[m.start():m.start()+160])
print(len(b), b[-100:])