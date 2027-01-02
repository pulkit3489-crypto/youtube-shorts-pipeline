import json
import unittest
from pathlib import Path
from pipeline.validate_scene import validate

class SceneContractTests(unittest.TestCase):
    def test_example_is_valid(self):
        data=json.loads(Path('pipeline/examples/proof-scene.json').read_text(encoding='utf-8'))
        self.assertEqual(validate(data), [])

    def test_rejects_unlocked_character(self):
        data=json.loads(Path('pipeline/examples/proof-scene.json').read_text(encoding='utf-8'))
        data['character']['identity_lock']=False
        self.assertTrue(any('identity_lock' in e for e in validate(data)))

    def test_rejects_duplicate_scene_ids(self):
        data=json.loads(Path('pipeline/examples/proof-scene.json').read_text(encoding='utf-8'))
        data['scenes'].append(dict(data['scenes'][0]))
        self.assertTrue(any('duplicate scene id' in e for e in validate(data)))

if __name__ == '__main__':
    unittest.main()
