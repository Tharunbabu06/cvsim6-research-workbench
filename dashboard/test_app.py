import unittest,copy
from fastapi.testclient import TestClient
from .app import app,jobs
from .domain import metadata,context,validate_parameters,validate_observations,REF,LOW,HIGH,display_conversion
from .evidence import resolve,evidence

class DashboardChecks(unittest.TestCase):
    def setUp(self):self.client=TestClient(app)
    def test_mapping_and_native_bounds(self):
        m=metadata();self.assertEqual(len(m['parameters']),23);self.assertEqual(len(m['outputs']),16)
        self.assertEqual([m['parameters'][i]['name'] for i in [4,5,13]],['C_l_sys','C_a','R_a'])
        self.assertEqual(m['parameters'][4]['unit'],'mL/mmHg');self.assertEqual(m['outputs'][13]['unit'],'L/min')
        self.assertAlmostEqual(LOW[4],.2);self.assertAlmostEqual(HIGH[13],1.3)
        self.assertAlmostEqual(display_conversion('resistance_summary_cgs',1),80)
        self.assertAlmostEqual(display_conversion('compliance_barye',1333.22),1)
        self.assertAlmostEqual(display_conversion('vascular_resistance_barye',1),1333.22)
    def test_validation_and_hidden_targets(self):
        changed=list(REF);changed[4]=.55;self.assertEqual(context(changed),context(REF))
        for val in [float('nan'),float('inf'),HIGH[0]+1]:
            wrong=list(REF);wrong[0]=val
            with self.assertRaises(ValueError):validate_parameters(wrong)
        with self.assertRaises(ValueError):validate_observations('lvef',{'1':120,'2':80,'12':55})
        self.assertEqual(set(validate_observations('pressures',{'1':120,'2':80,'12':.5})),{1,2})
    def test_sources_figures_and_no_calculation_on_load(self):
        before=len(jobs);r=self.client.get('/api/evidence');self.assertEqual(r.status_code,200);self.assertEqual(len(jobs),before)
        ev=r.json();self.assertTrue(ev['studies']['ordering']['data']['complete']);self.assertEqual(len(ev['figures']),16)
        for f in ev['figures']:self.assertEqual(self.client.get('/api/evidence/'+f['id']).status_code,200)
        self.assertEqual(len(ev['studies']['ordering']['sha256']),64)
    def test_allowlisted_downloads_and_private_truth(self):
        self.assertEqual(self.client.get('/api/evidence/ordering_cases').status_code,200)
        for name in ['private_reference.json','unknown','..%2F..%2FREADME.md']:
            self.assertEqual(self.client.get('/api/evidence/'+name).status_code,404)
        self.assertEqual(self.client.get('/api/jobs/unknown/download/private_reference.json').status_code,404)
    def test_saved_robustness_values_and_context(self):
        import json
        from .domain import ROOT
        ev=self.client.get('/api/evidence').json();data=ev['studies']['robustness']['data']
        source=json.loads((ROOT/ev['studies']['robustness']['source']).read_text())
        self.assertEqual(data,source);self.assertEqual(len(data['levels']),5)
        self.assertEqual(ev['robustness_design']['cases'],30)
        self.assertEqual(len(ev['robustness_design']['fixed_exact_indices']),19)
        self.assertEqual(data['counters']['ode_calls'],330)
        for x in data['levels'].values():self.assertGreater(x['CI99'][0],0)
        ex=data['examples']['misleading'];self.assertEqual((ex['case'],ex['arm'],ex['bias']),(2,'CO',.1))
        detail=next(x for x in ev['robustness_examples'] if x['case']==2 and x['arm']=='CO' and x['bias']==.1)
        self.assertAlmostEqual(detail['assumed_Cv'],detail['true_Cv']*1.1)
        self.assertEqual(self.client.get('/api/evidence/robustness_cases').status_code,200)
    def test_invalid_jobs_and_origin(self):
        self.assertEqual(self.client.post('/api/jobs',json={'kind':'train','payload':{}}).status_code,422)
        self.assertEqual(self.client.post('/api/jobs',json={'kind':'ode','payload':[]}).status_code,422)
        self.assertEqual(self.client.post('/api/jobs',json={},headers={'origin':'https://example.com'}).status_code,403)
        self.assertEqual(self.client.post('/api/jobs',json={'kind':'estimate','payload':{'parameters':REF,'seed':1,'combination':'lvef','observations':{'1':120,'2':80,'12':50}}}).status_code,422)
    def test_saved_noise_exact_values_and_no_worker_on_read(self):
        import json
        from .domain import ROOT
        from unittest.mock import patch
        with patch('dashboard.app.execute',side_effect=AssertionError('Calculation forbidden')):
            before=set(jobs);ev=self.client.get('/api/evidence').json();data=ev['studies']['noise']['data']
            self.assertEqual(data,json.loads((ROOT/ev['studies']['noise']['source']).read_text(encoding='utf-8')))
            self.assertEqual((data['logical_cells'],data['unique_fits'],data['cache_hits']),(300,180,120))
            self.assertEqual(data['counters']['ode_calls'],210)
            self.assertLess(data['scenarios']['LVEF_less_precise']['CI99'][0],0)
            self.assertLess(data['scenarios']['CO_more_precise']['CI99'][0],0)
            self.assertTrue(all(v['CI99'][1]>0 for v in data['scenarios'].values()))
            self.assertEqual(len(data['scenarios']['baseline']['arms']['LVEF']['MAE']),3)
            for key in ['noise_cases','noise_spec','noise_report','noise_protocol','manuscript_outline']:
                self.assertEqual(self.client.get('/api/evidence/'+key).status_code,200)
            self.assertEqual(set(jobs),before)
    def test_single_worker_guard_and_cancel(self):
        class Fake:
            def __init__(self):self.alive=True
            def is_alive(self):return self.alive
            def terminate(self):self.alive=False
            def join(self,timeout):pass
        fake=Fake();jobs['test-only']={'id':'test-only','kind':'ode','process':fake,'start':0}
        try:self.assertEqual(self.client.post('/api/jobs',json={'kind':'ode','payload':{'parameters':REF}}).status_code,409)
        finally:jobs.pop('test-only')
    def test_configured_archive_and_path_boundary(self):
        import json,hashlib
        from unittest.mock import patch
        from .domain import ROOT
        settings=json.loads((ROOT/'config/project_paths.json').read_text(encoding='utf-8'))
        archive=(ROOT/settings['evidence_store']).resolve()
        self.assertTrue(resolve('noise').is_relative_to(archive))
        self.assertTrue(resolve('forward').is_relative_to(archive))
        with patch.dict('dashboard.evidence.FILES',{'organisation_escape':'../repository_organisation_records/protected_before.json'}):
            self.assertEqual(self.client.get('/api/evidence/organisation_escape').status_code,404)
        for entry in json.loads((ROOT/'results/manifest.json').read_text()):
            self.assertEqual(hashlib.sha256((ROOT/entry['copy']).read_bytes()).hexdigest(),entry['sha256'])
            self.assertEqual(hashlib.sha256((ROOT/entry['source']).read_bytes()).hexdigest(),entry['sha256'])

if __name__=='__main__':unittest.main(verbosity=2)
