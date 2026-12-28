"""Regenerate result navigation and verify the existing pilot without inference."""
import subprocess,sys
from semantic_branch_core import ROOT
from semantic_branch_view import generate

def publish():
 generate()
 for path in (ROOT.parent/'_lib/build_index.py',ROOT.parent/'_lib/refresh_result_servers.py',ROOT/'_lib/semantic_branch_check.py',ROOT/'_lib/semantic_branch_detail_check.py'):
  subprocess.run([sys.executable,str(path)],check=True)
if __name__=='__main__':publish()
