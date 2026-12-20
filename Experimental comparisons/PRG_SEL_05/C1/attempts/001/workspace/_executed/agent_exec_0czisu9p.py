p='/tmp/gis_run_skg0inkp/workspace/analysis.py';s=open(p).read();s=s.replace('king_tracts[["GEOID", "NAME", "NAMELSAD", "ALAND", "AWATER"]].copy(),', 'king_tracts[["GEOID", "NAME", "NAMELSAD", "ALAND", "AWATER", "INTPTLAT", "INTPTLON"]].copy(),')
s=s.replace('cols = [c for c in ["GEOID", "NAME", "NAMELSAD", "ALAND", "AWATER", "LINEARID"] if c in chosen]', 'cols = [c for c in ["GEOID", "NAME", "NAMELSAD", "ALAND", "AWATER", "INTPTLAT", "INTPTLON", "LINEARID"] if c in chosen]')
open(p,'w').write(s)
