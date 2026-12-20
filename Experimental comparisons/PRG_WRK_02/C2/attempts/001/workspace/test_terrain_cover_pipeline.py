import numpy as np
from terrain_cover_pipeline import DEVELOPED_CODES, horn_slope_degrees


def test_horn_slope_plane_and_validity():
    # z = 0.1*x + 0.2*y, with 30 m cell spacing: slope is atan(sqrt(.1^2+.2^2)).
    yy, xx = np.mgrid[0:5, 0:6]
    z = 30.0 * (0.1 * xx + 0.2 * yy)
    valid = np.ones(z.shape, dtype=bool)
    slope, ok = horn_slope_degrees(z, valid, cell_size=30.0)
    expected = np.degrees(np.arctan(np.hypot(0.1, 0.2)))
    assert np.all(ok[1:-1, 1:-1])
    assert np.allclose(slope[1:-1, 1:-1], expected)
    assert not ok[0].any() and not ok[-1].any()


def test_nodata_neighborhood_excluded_and_zero_slope():
    z = np.zeros((5, 5), dtype=float)
    valid = np.ones((5, 5), dtype=bool)
    valid[2, 2] = False
    slope, ok = horn_slope_degrees(z, valid)
    assert np.all(slope[1:4, 1:4][ok[1:4, 1:4]] == 0)
    assert not ok[2, 2]
    assert not ok[1:4, 1:4].any()


def test_developed_class_definition():
    assert DEVELOPED_CODES == {21, 22, 23, 24}
    assert 11 not in DEVELOPED_CODES and 82 not in DEVELOPED_CODES
