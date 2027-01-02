import unittest

from scripts.generate_episode import (
    build_default_cast,
    enrich_shots_with_fallback,
    normalize_physical_execution_contract,
    validate_physical_execution_contract,
)


class PhysicalExecutionContractNormalizationTests(unittest.TestCase):
    def test_final_normalizer_covers_every_authored_beat_and_is_idempotent(self):
        shots = [{
            "animation": {"beats": [
                {"movement": "Kiggy taps the glass."},
                {"movement": "The glass slides across the table."},
                {"movement": "Kiggy catches the glass."},
                {"movement": "Kiggy holds the glass still."},
            ]}
        }]
        normalized = normalize_physical_execution_contract(shots)
        validate_physical_execution_contract(normalized)
        self.assertEqual(
            normalized[0]["animation"]["beats"][0]["movement"],
            "Kiggy taps the glass.",
        )
        first_pass = [
            (b["physics_and_contact"], b["camera_sync"])
            for b in normalized[0]["animation"]["beats"]
        ]
        normalize_physical_execution_contract(normalized)
        second_pass = [
            (b["physics_and_contact"], b["camera_sync"])
            for b in normalized[0]["animation"]["beats"]
        ]
        self.assertEqual(first_pass, second_pass)
        self.assertEqual(len(normalized[0]["animation"]["beats"]), 4)

    def test_missing_contract_labels_are_added_without_replacing_authored_action(self):
        topic = {"id": "test-physical-contract", "title": "Test mechanism", "hidden_mechanism": "A spring redirects force"}
        cast = build_default_cast(topic)
        authored = {
            "shot": 1,
            "animation": {
                "beats": [
                    {
                        "time": "0-1s",
                        "subject_asset_id": "character-hero",
                        "movement": "Kiggy pushes the spring-loaded lever.",
                        "physics_and_contact": "The hand grips the lever and the spring compresses.",
                        "camera_sync": "Track the hand and lever from the left.",
                    },
                    {
                        "time": "1-2s",
                        "subject_asset_id": "hero-mechanism",
                        "movement": "The lever rebounds and redirects the load.",
                        "physics_and_contact": "The lever rebounds with controlled damping.",
                        "camera_sync": "Hold the mechanism in the centre of frame.",
                    },
                    {
                        "time": "2-3s",
                        "subject_asset_id": "character-hero",
                        "movement": "Kiggy reacts and points at the result.",
                        "physics_and_contact": "Kiggy settles with both feet grounded.",
                        "camera_sync": "Finish on Kiggy's reaction.",
                    },
                ]
            },
        }
        shots = enrich_shots_with_fallback(
            [authored], topic, cast, {"heroProp": "generic_beam"}, "castle", brand={}
        )

        validate_physical_execution_contract(shots)
        self.assertIn("Kiggy pushes the spring-loaded lever.", shots[0]["animation"]["beats"][0]["movement"])
        for shot in shots:
            for beat in shot["animation"]["beats"]:
                self.assertIn("collisional bounding", beat["physics_and_contact"].casefold())
                self.assertIn("material state transitions", beat["physics_and_contact"].casefold())
                self.assertIn("raycast occlusion", beat["camera_sync"].casefold())


if __name__ == "__main__":
    unittest.main()
