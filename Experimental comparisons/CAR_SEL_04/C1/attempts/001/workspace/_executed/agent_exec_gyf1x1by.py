import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace("nm=str(r.get('name','Hospital')); typ=str(r.get('type','')).replace('_',' ').title()\n    label=nm if not typ or typ=='Nan' else f'{nm}\\n{typ}'", "typ=str(r.get('type','')).replace('_',' ').title()\n    # Source name values are only the state name, not facility names; label by recorded class.\n    label=f'OPEN — {typ}' if typ and typ!='Nan' else 'OPEN hospital'")
s=s.replace("sx=xmin+.045*(xmax-xmin); sy=ymin+.055*(ymax-ymin)","sx=xmin+.69*(xmax-xmin); sy=ymin+.055*(ymax-ymin)")
s=s.replace("- **Design/CRS:** EPSG:32618 (UTM zone 18N) is suitable for this local map and metric scale bar. Local roads are subdued, major roads emphasized, and hospitals are labeled with distinct symbols. Adjacent county polygons provide context only.","- **Design/CRS:** EPSG:32618 (UTM zone 18N) is suitable for this local map and metric scale bar. Local roads are subdued, major roads emphasized, and hospitals are labeled by type; the source name values are generic state-level text rather than facility names. Adjacent county polygons provide context only.")
open(p,'w').write(s)
print('patched')