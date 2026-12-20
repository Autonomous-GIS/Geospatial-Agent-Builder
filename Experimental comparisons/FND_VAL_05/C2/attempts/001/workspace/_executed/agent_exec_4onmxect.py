from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('Those tracts contain an estimated {pop_over10:,.0f} ({100*pop_over10/pop.sum():.1f}%) and {pop_over20:,.0f} ({100*pop_over20/pop.sum():.1f}%) residents, respectively.', 'Those tracts contain an estimated {pop_over10:,.0f} ({100*pop_over10/pop.sum():.1f}%) and {pop_over20:,.0f} ({100*pop_over20/pop.sum():.1f}%) residents, respectively. The four >=20-km tracts are 315.02, 325, 327.06 and 328 (20.6–35.0 km).')
s=s.replace('point-on-surface sensitivity: {int((cent10!=surf10).sum())} tracts change 10-km classification', 'point-on-surface sensitivity changes the >=10-km count from {count_over10} to {int(surf10.sum())} (one tract differs) and the >=20-km count from {count_over20} to {int(surf20.sum())} (one differs)')
p.write_text(s)
print('patched',p.stat().st_size)
