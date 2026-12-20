import os,glob
p=glob.glob(os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_py0tjkqg.py'))[0]
s=open(p).read().replace("ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])","ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(''); ax.set_ylabel('')")
s=s.replace("County boundaries and labels; OPEN/CLOSED symbols; north arrow, 10-mile scale, hierarchy and caveat.","County labels; teal OPEN circles / rust CLOSED squares; north arrow, 10-mile scale and caveat.")
# Save an updated re-runnable script in temp and run it
q=os.path.join(os.environ['AGENT_WORKSPACE'],'_tmp','render_maps.py'); open(q,'w').write(s)
exec(compile(s,q,'exec'))