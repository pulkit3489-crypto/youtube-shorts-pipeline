import json
import re
import tempfile
import unittest
from pathlib import Path

from pipeline.asset_router import route_episode_assets
from pipeline.director_engine import arrange_props_collision_free, generate_episode
from pipeline.run_pipeline import run_pipeline
from pipeline.validate_scene import validate_episode

ROOT = Path(__file__).resolve().parents[1]


class UnifiedPipelineTests(unittest.TestCase):
    def test_physics_and_weird_rules_episodes_pass_contract(self):
        for track, expected_slot in (("physics", "09:30"), ("weird_rules", "19:30")):
            ep = generate_episode(track=track)
            self.assertEqual(ep["schedule_slot_ist"], expected_slot)
            self.assertEqual(ep["character_lock"]["render_mode"], "2.5d_litcard")
            self.assertFalse(ep["character_lock"]["head_leaf_allowed"])
            self.assertEqual(validate_episode(ep), [])

    def test_validator_rejects_head_leaf_and_duplicate_assets_and_static_camera(self):
        ep = generate_episode(track="physics")
        ep["character_lock"]["head_leaf_allowed"] = True
        ep["scenes"][1]["camera"]["framing"] = ep["scenes"][0]["camera"]["framing"]
        ep["scenes"][1]["camera"]["angle"] = ep["scenes"][0]["camera"]["angle"]
        ep["scenes"][0]["assets"].append(dict(ep["scenes"][0]["assets"][0]))
        ep["scenes"][0]["environment"]["ambient_motion"].append("leaf on head")
        errors = validate_episode(ep)
        self.assertTrue(any("head_leaf_allowed" in e for e in errors))
        self.assertTrue(any("head leaf" in e.lower() for e in errors))
        self.assertTrue(any("repeats identical framing+angle" in e for e in errors))
        self.assertTrue(any("duplicate asset_id" in e for e in errors))

    def test_validator_rejects_3d_prop_colliding_with_kiggy(self):
        ep = generate_episode(track="physics")
        ep["scenes"][0]["assets"][0]["position"] = [0.0, 0.0, 0.0]
        errors = validate_episode(ep)
        self.assertTrue(any("collides with Kiggy" in e for e in errors))

    def test_dual_asset_router_retains_both_providers_without_duplicates(self):
        ep = generate_episode(track="physics")
        with tempfile.TemporaryDirectory() as tmp:
            manifest = route_episode_assets(ep, Path(tmp))
            self.assertGreater(manifest["counts"]["provider_a_3d"], 0)
            self.assertGreater(manifest["counts"]["provider_b_2d"], 0)
            self.assertEqual(manifest["duplicate_routing_count"], 0)
            self.assertTrue((Path(tmp) / "asset_manifest.json").is_file())

    def test_collision_free_arranger_keeps_props_grounded_and_clear(self):
        kiggy = [0.0, 0.0, 0.0]
        specs = [{"asset_id": f"p{i}", "provider": "provider_a_3d", "scale": 1.0} for i in range(5)]
        arranged = arrange_props_collision_free(kiggy, specs)
        for item in arranged:
            x, y, z = item["position"]
            self.assertEqual(y, 0.0)
            self.assertTrue(item["grounded"])
            self.assertGreaterEqual((x ** 2 + z ** 2) ** 0.5, 0.72)

    def test_end_to_end_dry_run_produces_bundle_and_srt(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = run_pipeline("weird_rules", Path(tmp), dry_run=True)
            self.assertEqual(bundle["schedule_slot_ist"], "19:30")
            self.assertTrue(Path(bundle["asset_manifest"]).is_file())
            self.assertTrue(Path(bundle["captions_srt"]).is_file())
            self.assertGreater(Path(bundle["captions_srt"]).stat().st_size, 100)

    def test_scheduler_and_licenses_and_refs_preserved(self):
        wf = (ROOT / ".github/workflows/daily-short.yml").read_text(encoding="utf-8")
        crons = re.findall(r'cron:\s*"([^"]+)"', wf)
        self.assertEqual(crons, ["0 4 * * *", "0 14 * * *"])
        for i in range(1, 9):
            self.assertTrue((ROOT / f"references/videos/{i}.mp4").is_file())
        manifest = json.loads((ROOT / "third_party/UPSTREAM_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["repositories"]), 5)
        self.assertIn("provider_a_3d", manifest["asset_generation_pipelines"])
        self.assertIn("provider_b_2d", manifest["asset_generation_pipelines"])
        self.assertFalse((ROOT / "third_party/charai/skins").exists())


if __name__ == "__main__":
    unittest.main()
