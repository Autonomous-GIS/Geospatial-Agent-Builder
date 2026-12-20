"""Check saved helpers against explicit expected results, not LLM pass claims."""
from __future__ import annotations

import ast
import json
import math
from pathlib import Path
import re
import uuid

from .research import digest


def syntax_findings(markdown):
    findings=[]
    for index,code in enumerate(re.findall(r"```python\s*\n(.*?)```",markdown,re.S),1):
        try:ast.parse(code)
        except SyntaxError as exc:
            findings.append(dict(block=index,line=exc.lineno,message=exc.msg))
    return findings


def equal_result(actual,expected,*,abs_tol=1e-9,rel_tol=1e-9):
    if isinstance(expected,bool) or expected is None or isinstance(expected,str):
        return type(actual) is type(expected) and actual==expected
    if isinstance(expected,(int,float)):
        return (not isinstance(actual,bool) and isinstance(actual,(int,float))
                and math.isfinite(actual) and math.isfinite(expected)
                and math.isclose(actual,expected,abs_tol=abs_tol,rel_tol=rel_tol))
    if isinstance(expected,list):
        return isinstance(actual,list) and len(actual)==len(expected) and all(
            equal_result(a,b,abs_tol=abs_tol,rel_tol=rel_tol) for a,b in zip(actual,expected))
    if isinstance(expected,dict):
        return isinstance(actual,dict) and actual.keys()==expected.keys() and all(
            equal_result(actual[k],v,abs_tol=abs_tol,rel_tol=rel_tol) for k,v in expected.items())
    raise ValueError("Expected results must be finite JSON values.")


def load_suite(path):
    data=json.loads(Path(path).read_text())
    cases=data.get("cases")
    if not isinstance(cases,list) or not 1<=len(cases)<=40:
        raise ValueError("A check suite needs 1–40 explicit cases.")
    ids=[]
    for c in cases:
        if not isinstance(c,dict) or not all(k in c for k in ("id","module","function","expected","reference")):
            raise ValueError("Each case needs id, module, function, expected and reference.")
        if not isinstance(c["reference"],str) or len(c["reference"].strip())<12:
            raise ValueError("Describe how the expected result was established.")
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",c["function"]):
            raise ValueError("Check function must be a plain Python function name.")
        for key in ("abs_tol","rel_tol"):
            value=c.get(key,1e-9)
            if isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value) or not 0<=value<=.01:
                raise ValueError("Check tolerances must be finite and between zero and 0.01.")
        # Reject non-finite/unsupported reference values before running code.
        if not equal_result(c["expected"],c["expected"]):raise ValueError("Reference is not finite JSON.")
        if not isinstance(c.get("args",[]),list) or not isinstance(c.get("kwargs",{}),dict):
            raise ValueError("args and kwargs need list/object shapes.")
        ids.append(c["id"])
    if len(set(ids))!=len(ids):raise ValueError("Check IDs must be unique.")
    return cases


def run_suite(cases, workspace, execute, *, origin="builder_authored"):
    """The sandbox returns raw function results; trusted host compares expectations.

    This checks ordinary implementation errors, not malicious implementations
    attempting to game the test. Independently supplied cases are labelled by
    their origin; self-authored checks are never relabelled independent.
    """
    workspace=Path(workspace).resolve()
    results=[];modules={}
    for case in cases:
        relative=Path(case["module"])
        module=(workspace/relative).resolve()
        if relative.is_absolute() or not module.is_relative_to(workspace) or not module.is_file() or (workspace/relative).is_symlink():
            raise ValueError("Check module must be a regular Python file in this workspace.")
        if module.suffix!=".py":raise ValueError("Check module must be Python.")
        modules[str(module.relative_to(workspace))]=digest(module.read_bytes())
        marker="BUILDER_RESULT_"+uuid.uuid4().hex+":"
        spec=json.dumps(dict(module=str(module),function=case["function"],args=case.get("args",[]),kwargs=case.get("kwargs",{})))
        code=f'''import importlib.util, json, sys
from pathlib import Path
specification = json.loads({spec!r})
sys.path.insert(0, str(Path(specification["module"]).parent))
spec = importlib.util.spec_from_file_location("builder_candidate_check", specification["module"])
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
value = getattr(module, specification["function"])(*specification["args"], **specification["kwargs"])
def convert(v):
    if hasattr(v, "tolist"): return v.tolist()
    if hasattr(v, "item"): return v.item()
    raise TypeError("Function result is not JSON-compatible")
print({marker!r} + json.dumps(value, default=convert, allow_nan=False))
'''
        execution=execute(code)
        row=dict(id=case["id"],reference=case["reference"],origin=origin,expected=case["expected"],passed=False,
                 execution_ok=bool(execution.get("ok")))
        if execution.get("ok"):
            matches=[line[len(marker):] for line in str(execution.get("stdout","")).splitlines() if line.startswith(marker)]
            if len(matches)==1:
                try:
                    actual=json.loads(matches[0]);row["actual"]=actual
                    row["passed"]=equal_result(actual,case["expected"],abs_tol=case.get("abs_tol",1e-9),rel_tol=case.get("rel_tol",1e-9))
                except (ValueError,TypeError):row["error"]="Check did not return a finite supported result."
            else:row["error"]="No unambiguous function result returned."
        else:row["error"]=str(execution.get("stderr") or execution.get("error") or "Execution failed.")[:2000]
        results.append(row)
    return dict(executed=True,passed=all(r["passed"] for r in results),origin=origin,results=results,
                module_hashes=modules,suite_sha256=digest(json.dumps(cases,sort_keys=True)))
