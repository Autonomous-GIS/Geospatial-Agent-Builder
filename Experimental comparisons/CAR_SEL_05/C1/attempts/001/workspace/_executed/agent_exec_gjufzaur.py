import os, pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('ax.set_title("Arizona counties | mapped road density", loc="left",\n             fontsize=16, fontweight="bold", color="#142c3a", pad=16)\nfig.text(0.125, 0.915,','fig.suptitle("Arizona counties | mapped road density", x=0.125, y=0.972, ha="left",\n             fontsize=16, fontweight="bold", color="#142c3a")\nfig.text(0.125, 0.925,')
s=s.replace('fig.subplots_adjust(left=0.04, right=0.91, top=0.88, bottom=0.055)','fig.subplots_adjust(left=0.04, right=0.91, top=0.86, bottom=0.055)')
p.write_text(s)
print('updated')