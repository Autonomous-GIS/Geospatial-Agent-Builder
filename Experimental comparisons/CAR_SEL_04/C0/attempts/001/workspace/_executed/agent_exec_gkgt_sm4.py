from pathlib import Path
p=Path('/tmp/gis_run_h8hbmjt5/workspace/analysis.py'); s=p.read_text()
s=s.replace('fig.add_artist(Line2D([0.746,0.766],[legend_y-0.037,legend_y-0.037],transform=fig.transFigure,\n                      marker="o",markersize=8,markerfacecolor="#b8443b",markeredgecolor="#153b50",lw=0))', 'fig.add_artist(Line2D([0.756],[legend_y-0.037],transform=fig.transFigure,\n                      marker="o",markersize=8,markerfacecolor="#b8443b",markeredgecolor="#153b50",lw=0))')
s=s.replace('method = ("Roads: Census MTFCC S1100/S1200/S1400; lines clipped to county.\\n"\n          "Counts are source features with positive length inside boundary.\\n"\n          "Hospitals filtered to PA, FIPS 42027, status OPEN.")', 'method = ("Roads: MTFCC S1100/S1200/S1400, clipped to county.\\n"\n          "Counts: source features with positive interior length.\\n"\n          "Hospitals: PA / FIPS 42027 / status OPEN.")')
p.write_text(s)
import runpy,os
runpy.run_path(str(p),run_name='__main__')
