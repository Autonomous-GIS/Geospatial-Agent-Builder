#!/usr/bin/env python3
"""Inventory and stage candidate input snapshots for 50 GIS-agent benchmark tasks.

This script intentionally contains no benchmark question text or answer keys.
Only files that are present, provenance-matched, and do not have known missing
prerequisites are staged. Staged inputs are NOT scientifically approved.

Run from anywhere:
  python 'Agent-builder/Benchmark/stage_task_inputs.py' self-test
  python 'Agent-builder/Benchmark/stage_task_inputs.py' audit
  python 'Agent-builder/Benchmark/stage_task_inputs.py' stage

Raw and prepared data remain intact. Output stays in gitignored Benchmark/data/.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from collections import Counter

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SFX = ["SEL", "PAR", "WRK", "DIA", "VAL"]
DOMAINS = ["CART", "DPM", "SPA", "MOD", "WEB", "URB", "HYD", "ENV", "PHL", "DIS"]

# Visible input names do not disclose reference answers, hidden judging categories,
# or known defect mechanisms. Source paths are derived from prepare_inputs.py.
P = {
  "bk_nta": ("prepared/nta_brooklyn.gpkg", "neighborhoods_brooklyn.gpkg"),
  "qn_nta": ("prepared/nta_queens.gpkg", "neighborhoods_queens.gpkg"),
  "bx_nta": ("prepared/nta_bronx.gpkg", "neighborhoods_bronx.gpkg"),
  "parks": ("prepared/parks_all_properties_repaired.gpkg", "parks_properties.gpkg"),
  "bk_sch": ("prepared/schools_brooklyn.gpkg", "schools_brooklyn.gpkg"),
  "qn_sch": ("prepared/schools_queens.gpkg", "schools_queens.gpkg"),
  "bx_sch": ("prepared/schools_bronx.gpkg", "schools_bronx.gpkg"),
  "bk_fac": ("prepared/facilities_brooklyn.csv", "facilities_brooklyn.csv"),
  "bx_fac": ("prepared/facilities_bronx.csv", "facilities_bronx.csv"),
  "bk_acs": ("prepared/acs_tracts_brooklyn.gpkg", "demographics_brooklyn_tracts.gpkg"),
  "qn_acs": ("prepared/acs_tracts_queens.gpkg", "demographics_queens_tracts.gpkg"),
  "bx_acs": ("prepared/acs_tracts_bronx.gpkg", "demographics_bronx_tracts.gpkg"),
  "places_nyc": ("prepared/places_nyc_tracts.csv", "health_nyc_tracts.csv"),
  "places_bk": ("prepared/places_tracts_brooklyn.gpkg", "health_brooklyn_tracts.gpkg"),
  "places_qn": ("prepared/places_tracts_queens.gpkg", "health_queens_tracts.gpkg"),
  "places_bx": ("prepared/places_tracts_bronx.gpkg", "health_bronx_tracts.gpkg"),
  "epa": ("prepared/epa_pm25_2024_panjny_candidate_rows.csv", "pm25_2024_monitor_records.csv"),
  "lan_pop": ("prepared/lancaster_2020_population_tracts.gpkg", "lancaster_population_tracts.gpkg"),
  "lan_sch": ("prepared/schools_lancaster_2021.gpkg", "lancaster_schools_2021.gpkg"),
  "gauge": ("prepared/conestoga_gauge_daily_2021.csv", "conestoga_daily_flow.csv"),
  "ny_tracts": ("raw/F01/tl_2024_36_tract.zip", "new_york_tracts_2024.zip"),
  "pa_tracts": ("raw/F01/tl_2024_42_tract.zip", "pennsylvania_tracts_2024.zip"),
  "nj_tracts": ("raw/F01/tl_2024_34_tract.zip", "new_jersey_tracts_2024.zip"),
}

# Data and benchmark-fixture requirements are intentionally conservative.
# Tasks are only staged if no known missing prerequisites remain. Every staged
# task still needs independent scientific acceptance and a reference result.
# Tuple: input aliases, unmet research/preparation prerequisites.
SPEC = {
 "CART": {
  "SEL": (["bk_nta", "bk_acs"], ["NTA-level older-adult counts or question geography revision"]),
  "PAR": (["bk_nta", "qn_nta", "parks", "bk_acs", "qn_acs"], ["Audited publicly accessible park inventory", "Neighborhood-level park/population aggregates"]),
  "WRK": (["bk_nta", "bk_acs", "parks"], ["NTA-level older-adult quantities", "Eligible public-park subset"]),
  "DIA": (["bk_nta", "bk_acs"], ["NTA older-adult table", "Two independently prepared conflicting map products"]),
  "VAL": (["bk_nta", "parks"], ["Audited neighborhood park-space measures", "Draft map for inspection"]),
 },
 "DPM": {
  "SEL": (["bk_fac", "bk_sch"], []),
  "PAR": (["bk_fac"], ["Second genuine, frozen FacDB release with schema history"]),
  "WRK": (["bk_fac", "bk_nta"], []),
  "DIA": (["bk_fac", "bk_nta"], ["Reproducible discrepant draft facilities inventory"]),
  "VAL": (["bk_fac", "bk_nta"], []),
 },
 "SPA": {
  "SEL": (["bk_nta", "bk_acs", "parks"], ["Audited publicly accessible parks", "Neighborhood population support"]),
  "PAR": (["bk_nta", "bk_acs", "parks"], ["Audited publicly accessible parks", "Neighborhood population support"]),
  "WRK": (["bk_nta", "qn_nta", "bk_sch", "qn_sch", "bk_acs", "qn_acs"], ["Population harmonized to neighborhood units, or revised tract-level wording"]),
  "DIA": (["bk_nta", "bk_sch"], ["Two independently constructed conflicting school summaries"]),
  "VAL": (["bk_nta", "bk_acs"], ["Older-adult shares at a consistent neighborhood support or revised tract-level wording"]),
 },
 "MOD": {
  "SEL": (["epa", "ny_tracts", "pa_tracts", "nj_tracts"], ["Explicit unsampled prediction locations", "Eligible site-year records and study-area predictors"]),
  "PAR": (["epa", "ny_tracts", "pa_tracts", "nj_tracts"], []),
  "WRK": (["epa", "ny_tracts", "pa_tracts", "nj_tracts"], []),
  "DIA": (["epa"], ["Two documented disagreeing prediction products and coverage"]),
  "VAL": (["epa"], ["Proposed model and test predictions/reference observations"]),
 },
 "WEB": {
  "SEL": (["bk_nta", "bk_sch", "parks"], []),
  "PAR": (["bk_nta", "bk_sch", "parks"], []),
  "WRK": (["bk_nta", "bk_sch", "bk_fac"], []),
  "DIA": (["bk_nta", "bk_fac"], ["Local feature-service/map mismatch fixture"]),
  "VAL": (["bk_nta", "bk_sch", "parks"], []),
 },
 "URB": {
  "SEL": (["bx_nta", "bx_fac", "bx_acs"], ["Matched Bronx parcel geometry and PLUTO attributes", "Planning scenario"]),
  "PAR": (["bx_nta", "bx_acs"], ["Matched Bronx parcel inventory", "Alternative development scenario assumptions"]),
  "WRK": (["bx_nta", "bx_acs"], ["Matched Bronx parcel inventory", "Two housing growth scenarios"]),
  "DIA": (["bx_nta"], ["Parcel and neighborhood draft housing totals with documented discrepancy"]),
  "VAL": (["bx_nta", "parks", "bx_acs"], ["Matched Bronx parcel inventory", "Housing scenario", "Audited park accessibility"]),
 },
 "HYD": {
  "SEL": (["gauge"], ["3DEP DEM for study catchment", "Fixed outlet point and matched hydrography"]),
  "PAR": (["gauge"], ["Catchment boundary", "Soil and land cover information", "Storm rainfall scenario"]),
  "WRK": (["gauge"], ["3DEP DEM", "Hydrography and outlet reference"]),
  "DIA": (["gauge"], ["Two divergent watershed-boundary map products", "DEM and outlet source"]),
  "VAL": (["gauge"], ["Simulated hydrograph at matching daily time resolution"]),
 },
 "ENV": {
  "SEL": ([], ["2020 and 2024 cloud/QA-checked surface reflectance scenes"]),
  "PAR": ([], ["Two comparable alternative image pairs"]),
  "WRK": ([], ["Scene reflectance and QA assets", "Supporting environmental layers"]),
  "DIA": ([], ["Two disagreeing vegetation-change products", "Underlying scene assets"]),
  "VAL": ([], ["Land-cover classification map", "Independent reference labels"]),
 },
 "PHL": {
  "SEL": (["places_nyc", "ny_tracts"], []),
  "PAR": (["places_nyc", "ny_tracts"], ["Two specified public-health priority indicators and their ranking support"]),
  "WRK": (["places_nyc", "ny_tracts"], ["Matched and verified SVI 2022 tract data"]),
  "DIA": (["places_nyc", "ny_tracts"], ["Two conflicting tract-level asthma summary products"]),
  "VAL": (["places_nyc", "ny_tracts"], ["Matched and verified SVI 2022 tract data"]),
 },
 "DIS": {
  "SEL": (["lan_pop", "lan_sch"], ["2021 Ida event-specific Lancaster flood footprint"]),
  "PAR": (["lan_pop", "lan_sch"], ["Two alternative verified flood-boundary reconstructions"]),
  "WRK": (["lan_pop", "lan_sch", "gauge"], ["2021 Ida flood footprint, timing and contextual evidence"]),
  "DIA": (["lan_pop"], ["Event-specific flood footprint", "Documented inflated draft exposure"]),
  "VAL": (["lan_pop"], ["Date-specific FEMA effective hazard map and/or historical property footprint data"]),
 },
}

def utcnow():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def registry():
    assert set(SPEC) == set(DOMAINS)
    assert all(set(SPEC[d]) == set(SFX) for d in DOMAINS)
    assert len(set(alias for alias, _ in P.values())) == len(P)
    rows = []
    for domain in DOMAINS:
        for suffix in SFX:
            files, prerequisites = SPEC[domain][suffix]
            assert len(files) == len(set(files))
            assert all(item in P for item in files)
            rows.append({"task_id": f"{domain}_{suffix}_01", "public_label": f"T{len(rows)+1:03d}",
                         "domain": domain, "prepared_aliases":files,
                         "unmet_prerequisites": prerequisites})
    assert len(rows) == 50 and len({x['task_id'] for x in rows}) == 50
    return rows

def provenance(data: Path):
    prepared = data / 'prepared' / 'preparation_report.json'
    raw = data / 'manifest.json'
    source_sums = {}
    if prepared.exists():
        obj=json.loads(prepared.read_text(encoding='utf-8'))
        for record in obj.get('outputs', []):
            source_sums[record['path']] = record['sha256']
    if raw.exists():
        obj=json.loads(raw.read_text(encoding='utf-8'))
        for sid, entry in obj.get('sources', {}).items():
            for record in entry.get('files', []):
                source_sums[record['relative_path']] = record['sha256']
    return source_sums

def inspect_candidate(data: Path, row: dict, expected: dict):
    issues = list(row['unmet_prerequisites'])
    found = []
    for alias in row['prepared_aliases']:
        relative, visible = P[alias]
        path = data / relative
        if not path.is_file():
            issues.append(f"Missing input file: {relative}")
            continue
        sha = expected.get(relative)
        if not sha:
            issues.append(f"No trusted SHA256 in preparation/download manifest: {relative}")
            continue
        if sha256(path) != sha:
            issues.append(f"SHA256 mismatch with preparation/download manifest: {relative}")
            continue
        found.append({"source_path": relative, "input_name": visible,
                      "sha256": sha, "bytes": path.stat().st_size})
    return {"task_id": row['task_id'],"public_label":row['public_label'],
            "domain":row['domain'],"status": "candidate_inputs_complete" if not issues else "blocked",
            "files":found,"issues":issues,"scientifically_accepted":False}

def load_questions(path: Path | None):
    if path is None:
        return {}
    obj=json.loads(path.read_text(encoding='utf-8'))
    if isinstance(obj,list):
        obj={x['task_id']: x['question'] for x in obj}
    if not isinstance(obj,dict):
        raise ValueError('Private question file must be a mapping of task IDs to text')
    ids = {x['task_id'] for x in registry()}
    if set(obj) != ids or any(not isinstance(x,str) or len(x.strip())<20 for x in obj.values()):
        raise ValueError('Private questions must contain all 50 task IDs with non-empty questions')
    return obj

def stage_one(data: Path, candidate: dict, questions: dict, force: bool):
    target=data/'task_packages'/candidate['public_label']
    if candidate['status']!='candidate_inputs_complete':
        return False
    tmp_parent=target.parent
    tmp_parent.mkdir(parents=True, exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.staging_',dir=tmp_parent))
    try:
        inputs=tmp/'inputs';inputs.mkdir()
        for f in candidate['files']:
            src=data/f['source_path']
            dest=inputs/f['input_name']
            shutil.copy2(src,dest)
            if sha256(dest)!=f['sha256']:
                raise ValueError(f"Copy changed unexpectedly: {f['input_name']}")
            dest.chmod(0o444)
        # The agent-visible manifest deliberately excludes task family and
        # hidden reference solutions, fixture defects and preparation caveats.
        visible={"schema_version":1,"status":"candidate_not_approved",
                 "files":[{"name":f['input_name'],"sha256":f['sha256'],"bytes":f['bytes']}
                          for f in candidate['files']]}
        (tmp/'input_manifest.json').write_text(json.dumps(visible,indent=2)+'\n',encoding='utf-8')
        if candidate['task_id'] in questions:
            (tmp/'question.txt').write_text(questions[candidate['task_id']].strip()+'\n',encoding='utf-8')
        (tmp/'README.txt').write_text(
            'Candidate GIS input snapshot. Source and evaluation files are held separately.\n'
            'Do not modify input files in place. Deliver outputs in your own work folder.\n',
            encoding='utf-8')
        if target.exists() or target.is_symlink():
            if not force:
                raise FileExistsError(f'{target} exists; use --force to replace its staged inputs')
            # Never remove unrecognized user artifacts or agent outputs.
            if not target.is_dir() or target.is_symlink() or target.parent.resolve() != tmp_parent.resolve():
                raise ValueError('Unsafe staged target path')
            names = {p.name for p in target.iterdir()}
            if not names <= {'inputs','input_manifest.json','question.txt','README.txt'} or 'input_manifest.json' not in names:
                raise FileExistsError(f'Non-staging files found under {target}; refusing to delete user work')
            old_inputs = target/'inputs'
            if not old_inputs.is_dir() or old_inputs.is_symlink():
                raise ValueError('Staged inputs missing or changed')
            old_meta = json.loads((target/'input_manifest.json').read_text(encoding='utf-8'))
            allowed = {x['name'] for x in old_meta.get('files',[])}
            if {x.name for x in old_inputs.iterdir()} != allowed or not all(x.is_file() and not x.is_symlink() for x in old_inputs.iterdir()):
                raise FileExistsError(f'Unexpected files inside {old_inputs}; refusing to delete user work')
            shutil.rmtree(target)
        tmp.rename(target)
        return True
    finally:
        if tmp.exists(): shutil.rmtree(tmp)

def write_reports(data: Path, results: list[dict]):
    dest = data/'task_packages'
    dest.mkdir(parents=True,exist_ok=True)
    status_counts=Counter(r['status'] for r in results)
    output={"schema_version":1,"generated_utc":utcnow(),"total_tasks":len(results),
            "status_counts":dict(status_counts),"scientifically_approved":0,
            "task_results":results}
    (dest/'staging_report.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    lines=['# GIS benchmark — task input staging','',
           'Candidate input presence only. **No question or package is scientifically approved.**','',
           f"Tasks: {len(results)}; candidate inputs complete: {status_counts.get('candidate_inputs_complete',0)}; blocked: {status_counts.get('blocked',0)}.",'',
           '| Task | Domain | Input status | Missing requirements |','|---|---|---|---|']
    for r in results:
        issue='; '.join(r['issues']).replace('|','/')
        lines.append(f"| {r['task_id']} | {r['domain']} | {r['status']} | {issue or 'None known; scientific and reference checks still required'} |")
    lines += ['', '## Before agent evaluation',
              '1. Complete missing data/fixture prerequisites for blocked questions.',
              '2. Blind-review each question and prepare independent hidden reference answers.',
              '3. Scientifically review candidate packages and freeze inputs and agent configurations.',
              '4. Keep the 50 private question texts and any reference solutions away from the Agent Builder during agent construction.', '']
    (dest/'staging_report.md').write_text('\n'.join(lines),encoding='utf-8')
    return output

def self_test():
    import unittest
    class Checks(unittest.TestCase):
        def test_catalog_complete(self):
            rows=registry()
            self.assertEqual(len(rows),50)
            self.assertEqual(len(set(x['public_label'] for x in rows)),50)
            self.assertEqual(Counter(x['domain'] for x in rows),{k:5 for k in DOMAINS})
        def test_all_filenames_are_unique_aliases(self):
            self.assertEqual(len(set(x[1] for x in P.values())),len(P))
        def test_missing_data_stays_blocked(self):
            with tempfile.TemporaryDirectory() as d:
                rows=registry()
                r=inspect_candidate(Path(d),rows[0],{})
                self.assertEqual(r['status'],'blocked')
                self.assertFalse(r['scientifically_accepted'])
        def test_complete_candidate_not_approved(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d); p=root/'prepared';p.mkdir()
                file=p/'facilities_brooklyn.csv';file.write_text('id,value\n1,A\n')
                row={'task_id':'DPM_VAL_01','public_label':'T010','domain':'DPM',
                     'prepared_aliases':['bk_fac'],'unmet_prerequisites':[]}
                status=inspect_candidate(root,row,{"prepared/facilities_brooklyn.csv":sha256(file)})
                self.assertEqual(status['status'],'candidate_inputs_complete')
                self.assertFalse(status['scientifically_accepted'])
                self.assertTrue(stage_one(root,status,{},False))
                target=root/'task_packages'/'T010'
                self.assertTrue((target/'inputs'/'facilities_brooklyn.csv').is_file())
                self.assertFalse((target/'question.txt').exists())
                self.assertNotIn('domain',(target/'input_manifest.json').read_text())
                self.assertEqual(json.loads((target/'input_manifest.json').read_text())['status'],'candidate_not_approved')
        def test_bad_checksum_does_not_stage(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);(root/'prepared').mkdir()
                file=root/'prepared'/'facilities_brooklyn.csv';file.write_text('a\n1\n')
                row={'task_id':'DPM_VAL_01','public_label':'T010','domain':'DPM',
                     'prepared_aliases':['bk_fac'],'unmet_prerequisites':[]}
                status=inspect_candidate(root,row,{"prepared/facilities_brooklyn.csv":"bad"})
                self.assertEqual(status['status'],'blocked')
                self.assertFalse(stage_one(root,status,{},False))
        def test_force_replaces_only_staged(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);(root/'prepared').mkdir()
                file=root/'prepared'/'facilities_brooklyn.csv';file.write_text('a\n1\n')
                row={'task_id':'DPM_VAL_01','public_label':'T010','domain':'DPM',
                     'prepared_aliases':['bk_fac'],'unmet_prerequisites':[]}
                status=inspect_candidate(root,row,{"prepared/facilities_brooklyn.csv":sha256(file)})
                stage_one(root,status,{},False)
                with self.assertRaises(FileExistsError):stage_one(root,status,{},False)
                (root/'task_packages'/'T010'/'extra.txt').write_text('user artifact')
                with self.assertRaises(FileExistsError):stage_one(root,status,{},True)
                self.assertTrue((root/'task_packages'/'T010'/'extra.txt').exists())
                (root/'task_packages'/'T010'/'extra.txt').unlink()
                stage_one(root,status,{},True)
                self.assertTrue(file.exists())
        def test_no_question_leak(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d); (root/'prepared').mkdir()
                file=root/'prepared'/'facilities_brooklyn.csv';file.write_text('a\n1\n')
                row={'task_id':'DPM_VAL_01','public_label':'T010','domain':'DPM',
                     'prepared_aliases':['bk_fac'],'unmet_prerequisites':[]}
                r=inspect_candidate(root,row,{"prepared/facilities_brooklyn.csv":sha256(file)})
                q={"DPM_VAL_01":"Assess whether the supplied layer is adequate for analysis."}
                stage_one(root,r,q,False)
                self.assertIn('Assess whether',(root/'task_packages'/'T010'/'question.txt').read_text())
                self.assertNotIn('DPM_VAL',(root/'task_packages'/'T010'/'input_manifest.json').read_text())
        def test_question_schema(self):
            with tempfile.TemporaryDirectory() as d:
                file=Path(d)/'q.json'
                file.write_text(json.dumps({'DPM_VAL_01':'x'*40}))
                with self.assertRaises(ValueError):load_questions(file)
        def test_status_report_has_all_50(self):
            with tempfile.TemporaryDirectory() as d:
                results=[{'task_id':r['task_id'],'domain':r['domain'],
                         'status':'blocked','issues':['missing']}
                         for r in registry()]
                rep=write_reports(Path(d),results)
                self.assertEqual(rep['total_tasks'],50)
                self.assertEqual(len(rep['task_results']),50)
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Checks)
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command',choices=('audit','stage','self-test'))
    ap.add_argument('--data',type=Path,default=DATA)
    ap.add_argument('--questions',type=Path,help='Private local JSON containing 50 task questions, never commit')
    ap.add_argument('--force',action='store_true',help='Replace existing task snapshot directories')
    args=ap.parse_args(argv)
    if args.command=='self-test':return self_test()
    data=args.data.resolve()
    if not data.exists():
        print(f'Missing data directory: {data}',file=sys.stderr);return 2
    expected=provenance(data)
    questions=load_questions(args.questions)
    results=[]
    for row in registry():
        result=inspect_candidate(data,row,expected)
        results.append(result)
    report=write_reports(data,results)
    if args.command=='stage':
        count=0
        for result in results:
            if result['status']!='candidate_inputs_complete':continue
            try:
                stage_one(data,result,questions,args.force)
                count+=1
            except Exception as exc:
                print(f"  STAGING FAILED {result['public_label']}: {type(exc).__name__}: {exc}",file=sys.stderr)
        print(f'Staged or refreshed {count} candidate snapshots; these are not scientifically approved.')
    for domain in DOMAINS:
        within=[r for r in results if r['domain']==domain]
        can=sum(r['status']=='candidate_inputs_complete' for r in within)
        print(f'{domain}: {can}/5 candidate input sets complete (scientific acceptance pending)')
    print('Read:',data/'task_packages'/'staging_report.md')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
