import os
W=os.environ['AGENT_WORKSPACE']
t='''import numpy as np
import pandas as pd
import pytest
from analysis import (EARTH_RADIUS_KM, build_analysis, haversine_km,
                      nearest_open_hospitals, population_summary)


def test_haversine_known_geographic_distances():
    assert haversine_km(30.0, -97.0, 30.0, -97.0) == pytest.approx(0.0, abs=1e-12)
    # One degree of longitude at the equator on the implementation's sphere.
    assert haversine_km(0, 0, 0, 1) == pytest.approx(2*np.pi*EARTH_RADIUS_KM/360, rel=1e-12)
    # Symmetry and nonnegative distance.
    a = haversine_km(30.2, -97.8, 30.5, -97.3)
    assert a > 0
    assert haversine_km(30.5, -97.3, 30.2, -97.8) == pytest.approx(a)


def test_nearest_open_uses_geographic_distance_and_ignores_closed():
    tracts = pd.DataFrame({'INTPTLAT':[0.0], 'INTPTLON':[0.0]})
    hospitals = pd.DataFrame({
        'hospital_id':[1,2,3], 'name':['near closed','open east','open farther'],
        'status':['CLOSED','OPEN','OPEN'], 'latitude':[0.0,0.0,1.0],
        'longitude':[0.0,1.0,0.0]})
    nearest = nearest_open_hospitals(tracts, hospitals).iloc[0]
    assert nearest.nearest_hospital_id == 2
    assert nearest.nearest_hospital_name == 'open east'
    assert nearest.nearest_open_hospital_km == pytest.approx(111.1950802, rel=1e-7)


def test_travis_county_reproducible_tract_and_population_results():
    r = build_analysis()
    summary = population_summary(r)
    assert len(r) == 290 and r.GEOID.is_unique
    assert r.GEOID.str.startswith('48453').all()
    assert summary['priority_tract_count'] == 10
    assert summary['priority_population_est'] == 51633
    assert summary['priority_below_poverty_est'] == 10743
    assert summary['priority_poverty_universe_est'] == 51101
    assert summary['county_population_est'] == 1330015
    assert summary['poverty_rate_q3_cutoff'] == pytest.approx(0.1501416430594901, abs=1e-12)
    assert summary['distance_q3_cutoff_km'] == pytest.approx(5.774560252277414, abs=1e-9)
    expected = {'48453002215','48453002222','48453002445','48453034400','48453034500',
                '48453034600','48453044800','48453044900','48453045800','48453046300'}
    assert set(r.loc[r.priority_flag, 'GEOID']) == expected
    # Check a geographically distinctive tract's nearest-facility distance too.
    far = r.set_index('GEOID').loc['48453045800']
    assert far.nearest_open_hospital_km == pytest.approx(20.502346, abs=1e-5)
    assert far.nearest_hospital_id == 51276574
    assert (r.priority_flag == (r.high_poverty & r.limited_proximity)).all()
    assert (r.high_poverty == (r.poverty_rate >= summary['poverty_rate_q3_cutoff'])).all()
    assert (r.limited_proximity == (r.nearest_open_hospital_km >= summary['distance_q3_cutoff_km'])).all()
    assert np.isfinite(r.nearest_open_hospital_km).all()
    assert (r.nearest_open_hospital_km >= 0).all()
'''
open(W+'/test_analysis.py','w').write(t)
print('created tests')