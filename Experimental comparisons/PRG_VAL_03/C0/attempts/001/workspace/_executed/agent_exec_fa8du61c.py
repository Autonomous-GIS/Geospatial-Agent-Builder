p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read()
s=s.replace('"open_facilities_within_radius"\n    ]', '"open_facilities_within_radius"\n    ]') # no-op
s=s.replace('"open_facilities_within_radius": len(contributors),\n', '"open_facilities_within_radius": len(contributors),\n            "external_open_facilities_contributing": sum(not county.covers(pt) for pt, _ in contributors),\n')
s=s.replace('fields = ["radius_km", "area_covered_km2", "county_area_km2", "county_percent_covered", "open_facilities_within_radius"]', 'fields = ["radius_km", "area_covered_km2", "county_area_km2", "county_percent_covered", "open_facilities_within_radius", "external_open_facilities_contributing"]')
s=s.replace('self.assertEqual(added["open_facilities_within_radius"], 2)', 'self.assertEqual(added["open_facilities_within_radius"], 2)\n            self.assertEqual(added["external_open_facilities_contributing"], 1)')
s=s.replace('The CSV facility count is the number of OPEN records within the listed distance of the county boundary (inside or outside).', 'The CSV reports OPEN records whose radius buffers can reach the county (including sites inside it) and, separately, the subset whose recorded point lies outside the county. This input has no external OPEN point within 10 km; external locations were still eligible and checked.')
open(p,'w').write(s)
print('patched')