import unittest

from scripts.generate_scene_assets import build_plan, select_asset_library


class AssetLibrarySelectionTests(unittest.TestCase):
    def test_nature_environment_selects_stylized_nature_pack(self):
        selected = select_asset_library("background", "golf fairway with oak trees, grass and rocks")
        self.assertEqual(selected["pack_id"], "quaternius-stylized-nature")
        self.assertEqual(selected["license"], "CC0-1.0")

    def test_technical_environment_selects_modular_scifi_pack(self):
        selected = select_asset_library("background", "futuristic test chamber with mechanical panels")
        self.assertEqual(selected["pack_id"], "quaternius-modular-sci-fi")

    def test_unmatched_hero_object_uses_semantic_builder_not_random_pack(self):
        selected = select_asset_library("object", "dimpled golf ball")
        self.assertEqual(selected["pack_id"], "three-live-procedural")

    def test_episode_plan_carries_pack_and_model_search_terms(self):
        episode = {
            "id": "asset-test",
            "title": "A test episode",
            "shots": [{
                "shot": 1,
                "visual": "Kiggy reveals an oak tree.",
                "camera": "establishing wide from a low three-quarter angle",
                "asset_count": 2,
                "asset_specifications": {
                    "background": {
                        "description": "A stylized golf fairway with oak trees",
                        "architecture_and_landmarks": ["oak tree line"],
                        "materials_and_textures": ["painted grass"],
                    },
                    "characters": [],
                    "objects": [{
                        "asset_id": "oak-tree-01",
                        "name": "Oak tree",
                        "asset_type": "nature",
                        "shape_and_details": "A stylized oak tree with broad canopy",
                        "preferred_model_search_terms": ["oak", "tree"],
                    }],
                },
            }],
        }
        plan = build_plan(episode)
        obj = next(a for a in plan["shots"][0]["assets"] if a["kind"] == "object")
        self.assertEqual(obj["asset_library"]["pack_id"], "quaternius-stylized-nature")
        self.assertEqual(obj["preferred_model_search_terms"], ["oak", "tree"])
        self.assertEqual(obj["asset_id"], "oak-tree-01")


if __name__ == "__main__":
    unittest.main()
