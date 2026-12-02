"""Static asset provenance/structure checks, without simulations or model loading."""
import hashlib,json,struct,unittest
from pathlib import Path
ROOT=Path(__file__).parent/'static'
class AnatomicalAssets(unittest.TestCase):
    def test_local_glb_hashes_and_supported_nodes(self):
        manifest=json.loads((ROOT/'anatomy/manifest.json').read_text())
        counts={}
        for item in manifest['assets']:
            data=(ROOT/'anatomy'/(item['view']+'.glb')).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(),item['sha256'])
            magic,version,length=struct.unpack_from('<4sII',data)
            self.assertEqual((magic,version,length),(b'glTF',2,len(data)))
            size,kind=struct.unpack_from('<II',data,12);self.assertEqual(kind,0x4E4F534A)
            gltf=json.loads(data[20:20+size])
            self.assertFalse(gltf.get('images'));self.assertFalse(gltf.get('animations'))
            self.assertTrue(all('uri' not in b for b in gltf['buffers']))
            names={n['name'] for n in gltf['nodes']}
            self.assertTrue({'Left ventricle','Right ventricle','Left atrium','Right atrium','Ascending aorta','Aortic arch','Superior vena cava','Left pulmonary artery','Right pulmonary artery'}<=names)
            counts[item['view']]=sum(gltf['accessors'][p['indices']]['count']//3 for m in gltf['meshes'] for p in m['primitives'])
        self.assertEqual(counts,{'exterior':118784,'cutaway':67168})
    def test_notices_and_local_vendor_hashes(self):
        credit=(ROOT/'anatomy/ATTRIBUTION.md').read_text()
        for term in ['BodyParts3D','CC-BY-SA 2.1 Japan','CC-BY-SA 4.0','42cdefa6','without adding caps']:
            self.assertIn(term,credit)
        manifest=json.loads((ROOT/'vendor/three/manifest.json').read_text())
        for name,item in manifest.items():
            self.assertEqual(hashlib.sha256((ROOT/'vendor/three'/name).read_bytes()).hexdigest(),item['sha256'])
        self.assertIn('The MIT License',(ROOT/'vendor/three/LICENSE').read_text())
if __name__=='__main__':unittest.main()
