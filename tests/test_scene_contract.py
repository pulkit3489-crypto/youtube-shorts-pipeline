import copy
import json
import unittest
from pathlib import Path

from pipeline.validate_scene import validate


class SceneContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example = json.loads(
            Path("pipeline/examples/proof-scene.json").read_text(encoding="utf-8")
        )

    def test_example_is_valid(self):
        self.assertEqual(validate(copy.deepcopy(self.example)), [])

    def test_rejects_unlocked_character(self):
        data = copy.deepcopy(self.example)
        data["character"]["identity_lock"] = False
        self.assertTrue(any("identity_lock" in error for error in validate(data)))

    def test_rejects_duplicate_scene_ids(self):
        data = copy.deepcopy(self.example)
        data["scenes"].append(copy.deepcopy(data["scenes"][0]))
        self.assertTrue(any("duplicate scene id" in error for error in validate(data)))

    def test_rejects_unknown_episode_fields(self):
        data = copy.deepcopy(self.example)
        data["legacy_generator"] = True
        self.assertTrue(any("unsupported field" in error for error in validate(data)))

    def test_rejects_empty_required_text(self):
        data = copy.deepcopy(self.example)
        data["scenes"][0]["camera"] = " "
        self.assertTrue(any("camera" in error for error in validate(data)))

    def test_rejects_short_visual_description(self):
        data = copy.deepcopy(self.example)
        data["scenes"][0]["visual"] = "too short"
        self.assertTrue(any("visual" in error for error in validate(data)))

    def test_rejects_boolean_duration(self):
        data = copy.deepcopy(self.example)
        data["scenes"][0]["duration_seconds"] = True
        self.assertTrue(any("duration_seconds" in error for error in validate(data)))

    def test_rejects_empty_motion_entry(self):
        data = copy.deepcopy(self.example)
        data["scenes"][0]["motion"].append(" ")
        self.assertTrue(any("motion entries" in error for error in validate(data)))

    def test_rejects_invalid_audio_fields(self):
        data = copy.deepcopy(self.example)
        data["scenes"][0]["audio"]["voiceover"] = ""
        data["scenes"][0]["audio"]["unexpected"] = "not allowed"
        errors = validate(data)
        self.assertTrue(any("voiceover" in error for error in errors))
        self.assertTrue(any("unsupported field" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
