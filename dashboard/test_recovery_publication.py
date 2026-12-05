"""Source-only publication boundary checks; never launch numerical work."""
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class RecoveryPublicationTests(unittest.TestCase):
    def test_ui_and_worker_dispatch_are_present(self):
        worker=(ROOT/'dashboard/worker.py').read_text(encoding='utf-8')
        html=(ROOT/'dashboard/static/index.html').read_text(encoding='utf-8')
        ui=(ROOT/'dashboard/static/recovery.js').read_text(encoding='utf-8')
        self.assertIn("kind=='recovery_fit'",worker)
        self.assertIn('recovery.js?v=recovery-v2',html)
        for phrase in ['A. Fit','B. Emulator','C. Parameter','D. Ambiguity','E. Computational','all 16']:
            self.assertIn(phrase,ui)
    def test_engine_and_study_stay_external(self):
        bridge=(ROOT/'dashboard/recovery.py').read_text(encoding='utf-8')
        launcher=(ROOT/'scripts/run_matched_measurements_v3.py').read_text(encoding='utf-8')
        self.assertIn("ROOT/'dashboard/recovery.py'",bridge)
        self.assertNotIn('def refine(',bridge)
        self.assertIn('INVAERT_CLONE',launcher)
        self.assertIn("if __name__=='__main__':main()",launcher)
        self.assertFalse((ROOT/'Model').exists())
        self.assertFalse((ROOT/'research/matched_measurements_v3.py').exists())

if __name__=='__main__':unittest.main()
