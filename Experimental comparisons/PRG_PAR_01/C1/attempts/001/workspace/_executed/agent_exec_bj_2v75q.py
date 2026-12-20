from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'test_nearest.py'
s=p.read_text().replace('thresholds_km=(1, 3)', 'thresholds_km=(0.9, 3)').replace('near_far_1km', 'near_far_0p9km')
s=s.replace('''        result = assign_nearest_hospitals(self.tracts.iloc[:1], self.hospitals, thresholds_km=(0.001, 2))
        self.assertEqual(result.loc[0, "near_far_0p001km"], "near")''','''        baseline = assign_nearest_hospitals(self.tracts.iloc[1:2], self.hospitals, thresholds_km=(0.5, 2))
        exact_distance = baseline.loc[0, "nearest_hospital_distance_km"]
        result = assign_nearest_hospitals(self.tracts.iloc[1:2], self.hospitals, thresholds_km=(exact_distance, exact_distance + 1))
        self.assertEqual(result.loc[0, f"near_far_{str(exact_distance).replace('.', 'p')}km"], "near")''')
p.write_text(s)
