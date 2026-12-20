import os,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']);p=w/'test_analysis.py';s=p.read_text().replace('from pyproj import Geod','from geographiclib.geodesic import Geodesic')
s=s.replace('    _, _, meters = Geod(ellps="WGS84").inv(0, 0, 1, 0)\n    assert got.nearest_distance_km == pytest.approx(meters / 1000, abs=1e-10)\n    assert got.nearest_distance_km == pytest.approx(111.31949, abs=0.001)','    expected = Geodesic.WGS84.Inverse(0, 0, 0, 1)["s12"] / 1000\n    assert got.nearest_distance_km == pytest.approx(expected, abs=1e-10)\n    assert got.nearest_distance_km == pytest.approx(111.31949, abs=0.001)')
p.write_text(s)
note=(w/'decision_note.md').read_text().replace('Recomputed selected distances independently with PyProj’s WGS84 geodesic implementation; maximum difference from CSV was 1.4e-14 km.','Independently checked 40 geographically spread tracts against exhaustive WGS84 inverses from GeographicLib (all 1,604 destinations per tract): no winner disagreements; selected-distance maximum difference was 3.6e-13 km. A full spherical Haversine ranking diagnostic')
# avoid duplicate phrase after replacement
note=note.replace('A full spherical Haversine ranking diagnostic ranking by unscaled','A spherical Haversine ranking diagnostic and ranking by unscaled')
(w/'decision_note.md').write_text(note)
print(note.splitlines()[4])