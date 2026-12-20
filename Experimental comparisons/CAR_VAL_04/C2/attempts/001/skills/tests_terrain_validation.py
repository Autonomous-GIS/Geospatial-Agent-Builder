"""Self-authored sanity checks; not an independent standards benchmark."""
import math
import numpy as np
from terrain_validation import residual_summary

def run():
    a = residual_summary([-3, 4])
    assert a["n"] == 2 and a["bias"] == 0.5 and a["median"] == 0.5
    assert a["rmse"] == math.sqrt(12.5) and a["mae"] == 3.5
    assert a["sd"] == math.sqrt(24.5) and a["p95_abs"] == 3.95
    b = residual_summary(np.array([[1., 2.], [np.nan, 9.]]), [[True, False], [True, True]])
    assert b["n"] == 2 and b["bias"] == 5.0 and b["rmse"] == math.sqrt(41)
    c = residual_summary([np.inf, np.nan, -np.inf])
    assert c == {"n": 0, "bias": None, "median": None, "rmse": None, "mae": None, "sd": None, "p95_abs": None}
    d = residual_summary([7])
    assert d["n"] == 1 and d["sd"] is None and d["rmse"] == 7.0
    # A constant signed offset should remain visible as bias, not disappear.
    e = residual_summary([2, 2, 2])
    assert e["bias"] == 2 and e["rmse"] == 2 and e["sd"] == 0
    print("5 self-authored cases passed")

if __name__ == '__main__': run()
