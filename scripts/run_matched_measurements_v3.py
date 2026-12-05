"""Run the separate reviewed comparison from an authorised external workspace.

This launcher does not bundle scientific code, assets or evidence. The external
runner enforces its own freeze, budgets and no-overwrite rules. No task runs on
import. See docs/RECOVERY_AND_MATCHED_STARTS.md before invoking.
"""
import os,runpy,sys
from pathlib import Path

def main():
    value=os.environ.get('INVAERT_CLONE')
    if not value:raise SystemExit('Set INVAERT_CLONE to the prepared research workspace first.')
    root=Path(value).expanduser().resolve()
    script=root/'research/matched_measurements_v3.py'
    if not script.is_file():raise SystemExit('Reviewed matched-start module missing in external workspace.')
    sys.path.insert(0,str(root))
    sys.argv[0]=str(script)
    runpy.run_path(str(script),run_name='__main__')

if __name__=='__main__':main()
