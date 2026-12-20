import pathlib,os
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'_executed/agent_exec_8fm6rn9e.py'; s=p.read_text()
s=s.replace("fig.suptitle('Pima County, Arizona',x=.10,y=.96,ha='left',fontsize=24", "fig.suptitle('Pima County, Arizona',x=.10,y=.98,ha='left',fontsize=22")
s=s.replace("fig.text(.10,.918,'Terrain relief", "fig.text(.10,.90,'Terrain relief")
s=s.replace("ax=fig.add_axes([.075,.135,.82,.73])", "ax=fig.add_axes([.075,.18,.82,.60])")
s=s.replace("cax=fig.add_axes([.91,.25,.018,.48])", "cax=fig.add_axes([.91,.24,.018,.48])")
exec(compile(s,str(p),'exec'))
