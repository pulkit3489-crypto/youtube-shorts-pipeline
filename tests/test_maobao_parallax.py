import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_maobao_parallax.py"
spec = importlib.util.spec_from_file_location("run_maobao_parallax", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class MaobaoManifestTests(unittest.TestCase):
    def test_rejects_missing_layers(self):
        errors = module.validate_scene({"scene_id": "s1", "narration": "A ball flies", "layers": []}, Path("/tmp"))
        self.assertTrue(any("3 to 6" in error for error in errors))

    def test_rejects_duplicate_depths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("bg.png", "mid.png", "fg.png"):
                (root / name).write_bytes(b"placeholder")
            scene = {
                "scene_id": "s1", "narration": "A ball flies",
                "layers": [{"file": "bg.png", "z": 900}, {"file": "mid.png", "z": 600}, {"file": "fg.png", "z": 600}],
                "camera": {"preset": "push_in"},
            }
            errors = module.validate_scene(scene, root)
            self.assertTrue(any("duplicates a z depth" in error for error in errors))

    def test_rejects_unsupported_camera(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("bg.png", "mid.png", "fg.png"):
                (root / name).write_bytes(b"placeholder")
            scene = {
                "scene_id": "s1", "narration": "A ball flies",
                "layers": [{"file": "bg.png", "z": 900}, {"file": "mid.png", "z": 600}, {"file": "fg.png", "z": 300}],
                "camera": {"preset": "random"},
            }
            errors = module.validate_scene(scene, root)
            self.assertTrue(any("unsupported camera" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
