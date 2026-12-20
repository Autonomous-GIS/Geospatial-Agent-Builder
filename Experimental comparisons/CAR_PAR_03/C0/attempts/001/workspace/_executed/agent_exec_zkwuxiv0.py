import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py');s=open(p).read(); old='''for tick, label in zip(cbar.get_ticks(), cbar.ax.get_yticklabels()):
    if np.isclose(tick, REFERENCE):
        label.set_fontweight("bold")
        label.set_text("20  ← reference")
cbar.ax.set_yticklabels([lab.get_text() for lab in cbar.ax.get_yticklabels()])'''; new='''cbar.set_ticks(np.arange(0, 41, 5))
cbar.set_ticklabels(["20 ← reference" if v == 20 else f"{v}" for v in range(0, 41, 5)])
for tick, label in zip(cbar.get_ticks(), cbar.ax.get_yticklabels()):
    if np.isclose(tick, REFERENCE):
        label.set_fontweight("bold")'''; assert old in s;s=s.replace(old,new);open(p,'w').write(s)
import subprocess
r=subprocess.run(['python',p],capture_output=True,text=True);print(r.returncode,r.stdout,r.stderr[:600])