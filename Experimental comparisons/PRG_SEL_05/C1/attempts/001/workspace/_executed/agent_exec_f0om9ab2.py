p='/tmp/gis_run_skg0inkp/workspace/analysis.py';s=open(p).read();s=s.replace('    cols = ["GEOID", "NAME", "NAMELSAD", "ALAND", "AWATER", "LINEARID"]\n', '    cols = [c for c in ["GEOID", "NAME", "NAMELSAD", "ALAND", "AWATER", "LINEARID"] if c in chosen]\n')
open(p,'w').write(s)
