from pathlib import Path
p=Path('/tmp/gis_run__3tn51v8/workspace/_executed/agent_exec_2at6c7ez.py')
t=p.read_text()
t=t.replace("code=r'''", 'code=r"""', 1)
t=t.replace('"""Create the Centre County tract poverty / hospital-neighborhood map.\n\nInputs are read-only under AGENT_DATA_DIR. All outputs go to AGENT_WORKSPACE.\nHospital neighborhoods are straight-line 5 km buffers in EPSG:26918, not routes.\n"""', '# Create the Centre County tract poverty / hospital-neighborhood map.\n# Inputs are read-only; outputs are written to AGENT_WORKSPACE.\n# Buffers are straight-line 5 km in EPSG:26918, not routes.',1)
t=t.replace("\n'''\n(w/'analysis.py').write_text(code)", '\n"""\n(w/\'analysis.py\').write_text(code)',1)
compile(t,'patched_wrapper.py','exec')
exec(compile(t,'patched_wrapper.py','exec'))