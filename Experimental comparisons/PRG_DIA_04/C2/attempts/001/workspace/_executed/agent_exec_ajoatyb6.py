import pathlib, os
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'; s=p.read_text(); s=s.replace('''        nearby_hospital_ids=("hospital_id", lambda s: ";".join(s.astype(str))),
        nearby_facilities=("hospital_id", lambda s: ""),
    )
    # Human-readable facility list retains IDs because source names can be generic.
''','''        nearby_hospital_ids=("hospital_id", lambda s: ";".join(s.astype(str))),
    )
    # Human-readable facility list retains IDs because source names can be generic.
'''); p.write_text(s)
