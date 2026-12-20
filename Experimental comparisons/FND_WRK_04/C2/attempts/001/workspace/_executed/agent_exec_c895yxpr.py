import pathlib,os
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'workflow.md'; t=p.read_text()
t=t.replace('The separate state intervals for the change are −3.370 to −2.934 µg/m³ (PA) and −1.901 to −0.933 µg/m³ (WA).', 'The relative declines are about 10.6 percentage points larger in PA (29.8% versus 19.2%; each uses its own 2023 baseline). The separate state intervals for the change are −3.370 to −2.934 µg/m³ (PA) and −1.901 to −0.933 µg/m³ (WA).')
t=t.replace('This composition-sensitive check is not the preferred fixed-site estimate, but does not reverse the conclusion.', 'This composition-sensitive check is not the preferred fixed-site estimate, but does not reverse the conclusion; the eligible network grows from 38 to 46 PA locations and from 19 to 20 WA locations between years, underscoring the reason to use a paired panel as primary.')
p.write_text(t)
print('updated workflow',p.stat().st_size)
