import os
p='_executed/agent_exec_ql_y_xsf.py'
s=open(p).read()
s=s.replace("ins.set_xlim(ix); ins.set_ylim(iy); ins.set_aspect('equal'); ins.set_xticks([]); ins.set_yticks([])","ins.set_xlim(ix); ins.set_ylim(iy); ins.set_aspect('equal'); ins.set_xticks([]); ins.set_yticks([]); ins.set_xlabel(''); ins.set_ylabel('')")
s=s.replace("bbox_to_anchor=(.5,-.055),ncol=2,frameon=False,fontsize=8,title_fontsize=8,handlelength=1.25,columnspacing=.8,labelspacing=.3", "bbox_to_anchor=(.5,-.055),ncol=5,frameon=False,fontsize=7.5,title_fontsize=8,handlelength=.9,columnspacing=.55,labelspacing=.3")
exec(compile(s,p,'exec'))