p='/tmp/gis_run_xbkr29rl/workspace/_executed/agent_exec_06hx9431.py'
s=open(p).read().replace("extent=(xmin,xmin+width*res,ymin+height*res,ymin)","extent=(xmin,xmin+width*res,ymin,ymin+height*res)")
s=s.replace("fig.add_axes([.20,.075,.60,.022])","fig.add_axes([.20,.095,.60,.022])")
s=s.replace("fig.text(.075,.036,'Relief illumination:","fig.text(.075,.025,'Relief illumination:")
s=s.replace("fig.text(.925,.036,'SOURCE:","fig.text(.925,.025,'SOURCE:")
# move comparison bottom shared bar higher and footnote lower if overlapping
s=s.replace("fig.add_axes([.22,.13,.56,.022])","fig.add_axes([.22,.145,.56,.022])")
s=s.replace("fig.text(.07,.055,'Both panels:","fig.text(.07,.045,'Both panels:")
open(p,'w').write(s)
exec(compile(s,p,'exec'))