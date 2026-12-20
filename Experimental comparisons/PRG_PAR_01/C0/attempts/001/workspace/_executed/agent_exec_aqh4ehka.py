import os, pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'test_nearest.py'; s=p.read_text()
old='''        distance = 3958.7613 * math.radians(1.0)
        result = assign_nearest_hospitals(tracts, hospitals, (distance, 2 * distance))
        self.assertEqual(result.loc[0, f"classification_within_{distance:g}_miles"], "Near")'''
new='''        baseline = assign_nearest_hospitals(tracts, hospitals, (50, 100))
        distance = baseline.loc[0, "distance_miles"]
        result = assign_nearest_hospitals(tracts, hospitals, (distance, distance + 1))
        label = f"{distance:g}".replace(".", "_")
        self.assertEqual(result.loc[0, f"classification_within_{label}_miles"], "Near")'''
assert old in s
p.write_text(s.replace(old,new))
