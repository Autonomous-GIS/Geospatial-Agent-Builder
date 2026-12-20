import runpy
runpy.run_path(str(__import__('pathlib').Path(__import__('os').environ['AGENT_WORKSPACE'])/'analysis.py'), run_name='__main__')