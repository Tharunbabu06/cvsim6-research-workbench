"""Pure JS display mapping and lifecycle source checks. No solver/model execution."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NODE=ROOT/'.venv-review/Lib/site-packages/playwright/driver/node.exe'

class CirculationDisplayChecks(unittest.TestCase):
    @unittest.skipUnless(NODE.exists(),'Uses existing isolated browser-QA Node runtime')
    def test_signed_zero_missing_and_repeatable_seek(self):
        script="""require('./dashboard/static/flow-playback.js');
const data={time:[0,1,2],flow:[[1,1,1],[-2,-2,-2],[0,0,0],null,[NaN,0,0],[.5,.5,.5]]};
const p=CVSimFlow.prepare(data);console.log(JSON.stringify({scale:p.scale,first:p.at(0),last:p.at(2),repeat:p.at(2),routes:CVSimFlow.routes}));"""
        value=json.loads(subprocess.check_output([str(NODE),'-e',script],cwd=ROOT,text=True))
        self.assertEqual(value['scale'],2);self.assertEqual(value['last'],value['repeat'])
        self.assertEqual(value['last']['phases'][:3],[.15,-.3,0])
        self.assertEqual(value['last']['flows'][3:5],[None,None])
        self.assertEqual([(r['from'],r['to']) for r in value['routes']],[(5,0),(0,1),(1,2),(2,3),(3,4),(4,5)])
    def test_visual_code_is_separate_and_has_resource_cleanup(self):
        text=(ROOT/'dashboard/static/circulation-scene.js').read_text(encoding='utf-8')
        for token in ['THREE.InstancedMesh','THREE.TubeGeometry','renderer.forceContextLoss()','observer.disconnect()','controls.dispose()','/anatomy/exterior.glb']:
            self.assertIn(token,text)
        self.assertNotIn('/api/jobs',text)
        panel=(ROOT/'dashboard/static/anatomy-panel.js').read_text(encoding='utf-8')
        self.assertIn('3D circulation illustration driven by CVSim-6 flow rates. Vessel geometry and cell motion are illustrative.',panel)
        self.assertIn('Static fallback',panel)
    def test_UI_entries_revalidate_and_have_revisioned_URLs(self):
        from fastapi.testclient import TestClient
        from .app import app
        client=TestClient(app)
        for path in ['/','/heart.js','/anatomy-panel.js']:
            response=client.get(path)
            self.assertEqual(response.status_code,200)
            self.assertIn('must-revalidate',response.headers['cache-control'])
        self.assertEqual(response.headers['x-workbench-ui'],'circulation-3d-r8')
        html=client.get('/').text
        self.assertIn('flow-playback.js?v=circulation-3d-r8',html)
        self.assertIn('anatomy-panel.js?v=circulation-3d-r8',html)

if __name__=='__main__':unittest.main()
