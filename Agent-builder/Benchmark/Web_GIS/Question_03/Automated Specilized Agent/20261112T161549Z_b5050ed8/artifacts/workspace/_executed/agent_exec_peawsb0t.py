import os,pathlib,shutil
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);APP=W/'brooklyn-webgis';shutil.rmtree(APP/'vendor',ignore_errors=True)
print((APP/'README.md').read_text())