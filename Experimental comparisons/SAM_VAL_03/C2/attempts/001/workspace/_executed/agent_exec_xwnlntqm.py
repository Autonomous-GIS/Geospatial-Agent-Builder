import pathlib,os
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text(); head=s[:s.index('rows = []')]
body=r'''rows = []
scenarios = [("all_defined_rates", valid)]
# This denominator screen is a diagnostic, not the primary sample or a claim
# that 100 is a universal reliability threshold.
scenarios.append(("denominator_ge_100_diagnostic", county.loc[county.poverty_universe_est >= 100].copy()))
for scenario, sample in scenarios:
    sg = tracts.loc[tracts.GEOID.isin(sample.GEOID)].merge(
        sample[["GEOID", "poverty_rate"]], on="GEOID", validate="one_to_one"
    ).sort_values("GEOID").reset_index(drop=True)
    sy = sg["poverty_rate"].to_numpy(dtype=float)
    assert len(sy) == len(sample) and np.isfinite(sy).all()
    for label, cls in [("Queen", Queen), ("Rook", Rook)]:
        w = cls.from_dataframe(sg, ids="GEOID")
        assert list(w.id_order) == sg.GEOID.tolist()
        assert w.n == len(sy) and not w.islands
        components = len(set(w.component_labels))
        cardinalities = np.array(list(w.cardinalities.values()))
        w.transform = "r"
        W = w.sparse.tocsr()
        assert np.allclose(np.asarray(W.sum(axis=1)).ravel(), 1.0)
        z = sy - sy.mean()
        denom = float(z @ z)
        S0 = float(W.sum())
        I = float((len(sy) / S0) * (z @ (W @ z)) / denom)
        check = Moran(sy, w, transformation="r", permutations=0).I
        assert np.isclose(I, check, atol=1e-12), (I, check)
        # Randomization null: shuffle rates across fixed tract locations.
        # Upper tail tests the prespecified positive-association alternative.
        rng = np.random.default_rng(SEED)
        idx = np.argsort(rng.random((P, len(sy))), axis=1)
        zp = sy[idx] - sy.mean()
        numer = np.einsum("ij,ij->i", zp, (W @ zp.T).T)
        Ip = (len(sy) / S0) * numer / denom
        exceed = int(np.count_nonzero(Ip >= I - 1e-14))
        p_upper = (exceed + 1) / (P + 1)
        rows.append({
            "sample_scenario": scenario, "weights": label,
            "variable": "below_poverty_est / poverty_universe_est",
            "denominator_filter": "positive denominator" if scenario == "all_defined_rates" else "poverty_universe_est >= 100 (diagnostic only)",
            "n_tracts": len(sy),
            "excluded_undefined_rate_tracts": len(county)-len(valid),
            "excluded_for_diagnostic_filter": len(valid)-len(sample) if scenario != "all_defined_rates" else 0,
            "rate_min": float(sy.min()), "rate_max": float(sy.max()),
            "mean_tract_rate_unweighted": float(sy.mean()),
            "weights_transform": "row-standardized",
            "neighbors_min": int(cardinalities.min()),
            "neighbors_mean": float(cardinalities.mean()),
            "neighbors_max": int(cardinalities.max()),
            "islands": len(w.islands), "components": components,
            "moran_I": I, "null_expected_I": float(-1/(len(sy)-1)),
            "permutation_test": "randomization, upper-tail (positive association)",
            "permutations": P, "seed": SEED,
            "upper_tail_exceedances": exceed, "p_upper": p_upper,
            "esda_I_check": float(check)
        })

out = pd.DataFrame(rows)
out.to_csv(OUT / "results.csv", index=False, float_format="%.10g")
print(out[["sample_scenario", "weights", "n_tracts", "moran_I", "null_expected_I", "upper_tail_exceedances", "p_upper", "neighbors_min", "neighbors_mean", "neighbors_max", "components"]].to_string(index=False))
'''
p.write_text(head+body)
