import os, glob, runpy
ws=os.environ['AGENT_WORKSPACE']
scripts=glob.glob(os.path.join(ws,'_executed','agent_exec_kqfd8bnp.py'))
assert scripts
src=open(scripts[0],encoding='utf-8').read()
old="text(ax,.221,.838,'older-adult counts are totals;"
new="text(ax,.255,.838,'older-adult counts are totals;"
assert old in src
src=src.replace(old,new)
# Save a reproducible build script with the final layout tweak
out=os.path.join(ws,'build_brooklyn_brief.py'); open(out,'w',encoding='utf-8').write(src)
exec(compile(src,out,'exec'),{})