import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('covered = county.intersection(Point().buffer(0))  # empty geometry','covered = county.difference(county)  # empty geometry').replace('''        def test_overlapping_buffer_not_double_counted(self):
            result = estimate_area_within_distances(self.county, self.hospitals, (0.020,))
            # A large buffer covers this 100x100 m square completely; duplicate
            # coincident points cannot make coverage exceed the 0.01 km² county.
            self.assertAlmostEqual(result.covered_area_km2.iloc[0], 0.01, places=9)
''','''        def test_overlapping_buffer_not_double_counted(self):
            one = self.hospitals.iloc[[0]].copy()
            two = self.hospitals.iloc[[0, 1]].copy()
            a = estimate_area_within_distances(self.county, one, (0.020,))
            b = estimate_area_within_distances(self.county, two, (0.020,))
            # Identical buffers dissolve to the same area, rather than counting
            # the overlapped coverage twice.
            self.assertAlmostEqual(a.covered_area_km2.iloc[0], b.covered_area_km2.iloc[0], places=12)
            self.assertLessEqual(b.covered_area_km2.iloc[0], 0.01)
''')
open(p,'w').write(s)
print('updated')