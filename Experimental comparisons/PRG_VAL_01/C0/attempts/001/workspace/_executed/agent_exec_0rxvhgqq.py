import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'test_pa_tract_acs.py')
s=open(p).read()
s=s.replace('    result = unittest.TestResult()\n    # Emit familiar unittest output while retaining a machine-readable report.\n    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)\n    result = runner.run(suite)\n    details = []\n    for test in result.testsRun and [] or []:\n        pass\n    # TestResult maintains only failures/errors; capture outcomes by wrapping a rerun\n    # is unnecessary: enumerate test method names and classify from runner result.\n', '    # Capture test IDs before unittest cleans the suite after execution.\n    test_names = [test.id() for test in suite]\n    # Emit familiar unittest output while retaining a machine-readable report.\n    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)\n    result = runner.run(suite)\n    details = []\n')
s=s.replace('    test_names = sorted(t.id() for t in suite)\n    for full_name in test_names:', '    for full_name in sorted(test_names):')
open(p,'w').write(s)
print('patched',len(s))