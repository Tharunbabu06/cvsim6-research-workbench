"""Standalone report-display asset checks; no external workspace or models."""
import hashlib
import json
import unittest
from pathlib import Path

STATIC = Path(__file__).parent / 'static'

class ReportAssets(unittest.TestCase):
    def test_local_equation_renderer_integrity_and_notice(self):
        folder = STATIC / 'vendor/katex'
        manifest = json.loads((folder / 'manifest.json').read_text())
        self.assertEqual(manifest['version'], '0.16.11')
        for name, digest in manifest['files'].items():
            self.assertEqual(hashlib.sha256((folder / name).read_bytes()).hexdigest(), digest)
        self.assertIn('MIT License', (folder / 'LICENSE').read_text())
        self.assertIn('trust:false', (STATIC / 'review.js').read_text())

    def test_review_dependencies_and_legacy_bookmarks(self):
        html = (STATIC / 'index.html').read_text(encoding='utf-8')
        for name in ['review.js', 'review.css', 'vendor/katex/katex.min.js', 'vendor/katex/katex.min.css']:
            self.assertIn(name, html)
            self.assertTrue((STATIC / name).is_file())
        for key in ['overview', 'explorer', 'estimation', 'heart', 'research', 'evidence']:
            self.assertIn('data-page="' + key + '"', html)

if __name__ == '__main__':
    unittest.main()
