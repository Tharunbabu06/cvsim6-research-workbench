"""Saved-only report, byte-preserving downloads and untrusted Markdown checks."""
import hashlib,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from .app import app,jobs
from .evidence import resolve,FILES
from .reports import render_source,registered_link,catalog

class ReportChecks(unittest.TestCase):
    def setUp(self):self.client=TestClient(app)
    def test_ordering_report_is_formatted_and_download_is_original(self):
        key='MEASUREMENT_ORDERING_CONFIRMATION_REPORT';before=set(jobs)
        report=self.client.get('/api/reports/'+key);self.assertEqual(report.status_code,200)
        value=report.json();self.assertEqual(value['title'],'Measurement Ordering Confirmation Report')
        self.assertIn('<table>',value['html']);self.assertIn('<h2',value['html']);self.assertIn('/api/evidence/ordering_plot',value['html'])
        self.assertIn('#report=ordering_protocol',value['html'])
        download=self.client.get(value['download_url']);self.assertEqual(download.content,resolve(key).read_bytes())
        self.assertIn(resolve(key).name,download.headers['content-disposition']);self.assertIn('attachment',download.headers['content-disposition'])
        self.assertEqual(hashlib.sha256(download.content).hexdigest(),value['sha256']);self.assertEqual(set(jobs),before)
    def test_every_registered_report_can_be_read_and_downloaded(self):
        for item in catalog():
            if item['readable'] and item['available']:
                with self.subTest(item=item['id']):
                    response=self.client.get('/api/reports/'+item['id']);self.assertEqual(response.status_code,200)
                    download=self.client.get(item['download_url']);self.assertEqual(download.content,resolve(item['id']).read_bytes())
    def test_download_names_and_types_for_csv_json(self):
        for key,mime in [('ordering_cases','text/csv'),('ordering','application/json'),('noise_cases','text/csv'),('noise','application/json')]:
            r=self.client.get('/api/evidence/'+key);self.assertEqual(r.content,resolve(key).read_bytes())
            self.assertTrue(r.headers['content-type'].startswith(mime));self.assertIn('attachment',r.headers['content-disposition'])
            self.assertIn(resolve(key).name,r.headers['content-disposition'])
    def test_raw_report_bookmark_redirects_to_reader(self):
        r=self.client.get('/api/evidence/MEASUREMENT_ORDERING_CONFIRMATION_REPORT',follow_redirects=False)
        self.assertEqual(r.status_code,303);self.assertEqual(r.headers['location'],'/#report=MEASUREMENT_ORDERING_CONFIRMATION_REPORT')
    def test_unregistered_paths_images_and_script_are_blocked(self):
        key='MEASUREMENT_ORDERING_CONFIRMATION_REPORT'
        text='''# Safe title

<script>window.pwned=1</script><img src="https://tracker.invalid/x" onerror="window.pwned=2">
<iframe src="file:///C:/secret"></iframe>
[unsafe](javascript:alert(1))
[private](../baseline_outputs/dashboard_runs/private_reference.json)
![unapproved](../../.env)

$$ x^2 + y^2 = 1 $$
'''
        result=render_source(key,text)
        for danger in ['<script','<iframe','onerror=','javascript:','https://tracker.invalid','file:///','src="../../']:
            self.assertNotIn(danger,result)
        self.assertIn('Figure unavailable',result);self.assertIn('report-math',result)
        self.assertIsNone(registered_link(key,'../../.env'));self.assertIsNone(registered_link(key,'data:text/html,<script>x</script>'))
        self.assertIsNone(registered_link(key,'https://tracker.invalid/x',image=True))
    def test_missing_and_nonreport_items_fail_readably(self):
        for key in ['not_registered','private_reference.json','ordering_cases']:
            r=self.client.get('/api/reports/'+key);self.assertEqual(r.status_code,404);self.assertIn('Report unavailable',r.json()['detail'])
    def test_approved_figures_and_encoded_relative_links(self):
        self.assertEqual(registered_link('STRUCTURAL_RESULTS_EXPLAINED','../baseline_outputs/structural_original_20261128T124233_897889Z/worktree/Model/CVSIM6/Structural_id_study/fig/realnvp/id%20%3D%200.png',image=True),'/api/evidence/baseline_hr')
        self.assertEqual(registered_link('MEASUREMENT_ORDERING_CONFIRMATION_REPORT','#scope'), '#report=MEASUREMENT_ORDERING_CONFIRMATION_REPORT&anchor=scope')
    def test_saved_exploration_is_read_only_and_downloads_exact_bytes(self):
        from .domain import ROOT
        before=set(jobs);items=self.client.get('/api/exploration/saved').json()
        self.assertTrue(items)
        item=items[0];run=self.client.get('/api/jobs/'+item['id']).json()
        self.assertEqual(run['status'],'completed');self.assertEqual(len(run['result']['comparison']),16)
        for name in ['result.json','outputs.csv','parameters.csv']:
            data=self.client.get('/api/jobs/'+item['id']+'/download/'+name)
            self.assertEqual(data.content,(ROOT/'baseline_outputs/dashboard_runs'/item['id']/name).read_bytes())
            self.assertIn('attachment',data.headers['content-disposition'])
        self.assertEqual(self.client.get('/api/jobs/'+item['id']+'/download/private_reference.json').status_code,404)
        self.assertEqual(set(jobs),before)

if __name__=='__main__':unittest.main()
