import os
W=os.environ['AGENT_WORKSPACE'];p=os.path.join(W,'_executed','agent_exec_56bjpesq.py');src=open(p).read()
old="fig.text(.06,.025,'*Assumes uniform population within each tract; not a count of people inundated or harmed. Footprint source, method, timestamp and observed/modelled status undocumented. Not for operational use.',fontsize=7.8,color='#73343b');fig.text(.94,.025,'CRS: NAD83 / UTM zone 18N (EPSG:26918)  •  Sources: supplied project files',fontsize=7.0,color='#536779',ha='right')"
new="fig.text(.06,.025,'*Uniform within-tract allocation; not impacted persons. Footprint provenance, timing and observed/modelled status are undocumented; retrospective screening only.',fontsize=7.8,color='#73343b')"
assert old in src
exec(src.replace(old,new))