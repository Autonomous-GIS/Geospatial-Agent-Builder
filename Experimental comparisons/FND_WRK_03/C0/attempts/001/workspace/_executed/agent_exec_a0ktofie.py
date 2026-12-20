# quick outputs and audit stats, recreate saved tables in process
import os
# values from recalculation needed? fresh vars absent: persist by rerun? prior execution outputs not persist. rerun table generation from existing script impossible variables. execute source script from _executed?
import glob
files=glob.glob(os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_uh9mm09o.py'))
print(files)