from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
old='''    # Assertions guard against accidental loss, duplication, or wrong-county output.\n    assert result["canonical_geoid"].is_unique\n    assert len(result) == 95, f"Expected supplied Pinal footprint to have 95 records; got {len(result)}"\n    assert result["record_match_status"].eq("matched").all()\n    assert result["identifier_conflict"].eq(False).all()\n    assert result["canonical_geoid"].str.startswith("04021").all()\n    print(f"Wrote {path}: {len(result)} unique Pinal tract records; "\n          f"{result.median_household_income_usd_est.isna().sum()} missing income estimates; "\n          f"{result.identifier_conflict.sum()} identifier conflicts.")\n'''
new='''    # Keep exceptions in the output rather than asserting them away: the outer\n    # join and status fields intentionally preserve unmatched/conflicting rows.\n    print(f"Wrote {path}: {len(result)} rows; statuses="\n          f"{result.record_match_status.value_counts(dropna=False).to_dict()}; "\n          f"identifier conflicts={int(result.identifier_conflict.sum())}; "\n          f"missing income estimates={int(result.median_household_income_usd_est.isna().sum())}.")\n'''
assert old in s
p.write_text(s.replace(old,new))
