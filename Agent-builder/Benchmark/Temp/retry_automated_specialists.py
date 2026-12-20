#!/usr/bin/env python3
"""Retry explicitly selected failed automated questions without overwriting attempts."""
import argparse
import os
import signal
from pathlib import Path
from dotenv import load_dotenv
from run_automated_specialists import AutomatedExperiment, MAPPING
from run_manual_experiments import REPO, write_json


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build-batch',type=Path,required=True)
    p.add_argument('--previous-run',type=Path,required=True)
    p.add_argument('--task',action='append',required=True,choices=[f'{s}/Question_{n:02d}' for s in MAPPING for n in range(1,6)])
    p.add_argument('--workers',type=int,default=10)
    a=p.parse_args()
    if not 1<=a.workers<=10:p.error('Use 1–10 workers')
    load_dotenv(REPO/'.env',override=False)
    if not os.environ.get('OPENAI_API_KEY'):p.error('Missing OPENAI_API_KEY')
    import json
    previous=json.loads((a.previous_run/'status.json').read_text())
    if any(previous['tasks'][k]['execution_status'] not in {'failed','timed_out','runner_error'} for k in a.task):p.error('Only retry failed questions')
    active=sum(t['execution_status']=='running' for t in previous['tasks'].values())
    if active+min(a.workers,len(a.task))>10:p.error('Combined active workers would exceed ten')
    exp=AutomatedExperiment(a.build_batch,a.workers)
    exp.selected_tasks=list(dict.fromkeys(a.task));exp.specialties=list(dict.fromkeys(k.split('/')[0] for k in exp.selected_tasks))
    exp.workers=min(a.workers,len(exp.selected_tasks))
    for sig in (signal.SIGINT,signal.SIGTERM):signal.signal(sig,lambda *_:exp.stop.set())
    exp.prepare()
    write_json(exp.root/'retry_of.json',{'previous_run':str(a.previous_run.resolve()),'tasks':exp.selected_tasks,'reason':'Retry failed model execution; original attempt and usage retained.'})
    print('Retry experiment directory:',exp.root,flush=True)
    return exp.run()


if __name__=='__main__':raise SystemExit(main())
