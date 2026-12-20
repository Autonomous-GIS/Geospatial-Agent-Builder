from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'recommendation.md'
s=p.read_text()
needle='This supports saying that recorded annual means were generally lower across this matched subset—not that every Washington place or resident experienced that change.\n'
replace=needle+'As a sensitivity check, using only the most frequently reported POC at each site (rather than averaging co-located POCs) yields 18 eligible pairs and an equal-site mean change of about −1.33 µg/m³. The similar direction/magnitude is reassuring descriptively, while the different stream selection underscores that monitor comparability should be verified.\n'
assert needle in s
p.write_text(s.replace(needle,replace),encoding='utf-8')
print('updated',p.stat().st_size)
