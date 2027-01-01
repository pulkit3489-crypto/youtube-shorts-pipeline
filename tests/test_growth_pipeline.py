import re
import unittest
from pathlib import Path

from scripts.generate_community_posts import build_community_schedule
from scripts.generate_episode import build_default_signs, build_fallback_hook, build_prompt, build_story_fallback, sanitize_signs, valid_opening_hook
from scripts.audio_timing import fallback_directed_segments, parse_directed_segments
from scripts.mix_scene_sfx import build_events


class OpeningHookTests(unittest.TestCase):
    def test_hook_must_be_the_exact_short_first_sentence(self):
        self.assertTrue(valid_opening_hook("The bridge just buckled.", "The bridge just buckled. The crowd froze."))
        self.assertTrue(valid_opening_hook("The bridge just buckled!", "The bridge just buckled. The crowd froze."))
        self.assertFalse(valid_opening_hook("A bridge buckled.", "The test started. A bridge buckled."))
        self.assertFalse(valid_opening_hook("The bridge buckled", "The bridge buckled. The crowd froze."))
        self.assertFalse(valid_opening_hook("The bridge buckled. The crowd froze.", "The bridge buckled. The crowd froze."))
        self.assertFalse(valid_opening_hook("One two three four five six seven eight nine ten eleven twelve thirteen.", "One two three four five six seven eight nine ten eleven twelve thirteen."))

    def test_fallback_scripts_open_with_a_hook(self):
        cast = [{"name": "Mayor"}, {"name": "Toby"}, {"name": "Witness"}]
        physics = build_story_fallback({"looks_wrong": "build a wavy wall"}, cast)
        weird = build_story_fallback({"weird_rule": "Every echo costs a coin"}, cast, "weird_rules")
        self.assertTrue(physics.startswith(build_fallback_hook(cast, "physics")))
        self.assertTrue(weird.startswith(build_fallback_hook(cast, "weird_rules")))





class SceneFoleyTests(unittest.TestCase):
    def test_script_cues_create_restrained_events_and_respect_silence(self):
        episode = {
            "shots": [{
                "timestamp": "0.0-1.2s",
                "sound_design": {
                    "foley": ["wooden hinge creak"],
                    "impact_sfx": ["heavy metal impact"],
                },
            }]
        }
        words = [
            {"w": "Kiggy", "s": 0.0, "e": 0.2},
            {"w": "opens", "s": 0.6, "e": 0.8},
        ]
        events = build_events(episode, 1.2, words)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["kind"], "metal")
        self.assertGreater(events[0]["time"], 0.8)

    def test_unrecognised_cues_do_not_create_random_sounds(self):
        episode = {
            "shots": [{
                "timestamp": "0-2s",
                "sound_design": {"foley": ["quiet room tone"], "impact_sfx": []},
            }]
        }
        self.assertEqual(build_events(episode, 2.0, []), [])


class DirectedAudioTests(unittest.TestCase):
    def test_exact_pause_is_inserted_without_changing_spoken_words(self):
        plain = "Kiggy dropped the key. The old door finally opened."
        directed = "[curious] Kiggy dropped the key. [pause 0.4s] [surprised] The old door finally opened."
        self.assertEqual(
            parse_directed_segments(directed, plain),
            [("Kiggy dropped the key.", 0.4), ("The old door finally opened.", 0.0)],
        )

    def test_pause_is_rejected_if_words_differ_or_pause_is_not_exact(self):
        plain = "Kiggy dropped the key. The door opened."
        self.assertEqual(parse_directed_segments("[pause 0.4s] Kiggy dropped the key. The door opened.", plain), [])
        self.assertEqual(parse_directed_segments("Kiggy dropped the key. [pause 0.3s] The door opened.", plain), [])
        self.assertEqual(parse_directed_segments("Kiggy dropped the key. [pause 0.4s] The door opened again.", plain), [])

    def test_fallback_pause_preserves_exact_plain_narration_words(self):
        plain = "Kiggy dropped the key. The old door finally opened."
        segments = fallback_directed_segments(plain)
        self.assertEqual(len(segments), 2)
        self.assertEqual(segments[0][1], 0.4)
        self.assertEqual(segments[1][1], 0.0)
        self.assertEqual(" ".join(part for part, _ in segments), plain)

    def test_fallback_pause_handles_single_sentence_without_losing_words(self):
        plain = "Kiggy pulled the lever and the heavy gate finally moved."
        segments = fallback_directed_segments(plain)
        self.assertEqual(len(segments), 2)
        self.assertEqual(segments[0][1], 0.4)
        self.assertEqual(" ".join(part for part, _ in segments), plain)



class StoryQualityPromptTests(unittest.TestCase):
    def test_both_tracks_require_character_attachment_and_story_worlds(self):
        brand = {"channel": {"name": "Wiki Kiwi", "handle": "@wiggykiwi"}}
        topic = {"id": "wr-test-01", "title": "The Borrowed Door", "tone": "mystery"}
        for track in ("physics", "weird_rules"):
            prompt = build_prompt(topic, brand, "", track=track)
            self.assertIn("VIEWER ATTACHMENT & CHARACTER CONTINUITY", prompt)
            self.assertIn("VISUAL WORLD & ART-DIRECTION CONTRACT", prompt)
            self.assertIn("No blank white/grey floor", prompt)
            self.assertIn('"show_board": bool', prompt)
            self.assertIn("Preserve the same physical location", prompt)
            self.assertIn("unless the narration explicitly moves", prompt)
            self.assertNotIn("EACH scene its own unmistakably different background environment", prompt)

    def test_reference_visual_language_is_assigned_to_the_correct_track(self):
        brand = {"channel": {"name": "Wiki Kiwi", "handle": "@wiggykiwi"}}
        topic = {"id": "wr-test-01", "title": "The Borrowed Door", "tone": "mystery"}
        for track in ("physics", "weird_rules"):
            prompt = build_prompt(topic, brand, "", track=track)
            self.assertIn("STYLE_BIBLE.md", prompt)
            self.assertIn("Pivot word \"You see,\"", prompt)
            self.assertNotIn("STRUCTURE A — COMPETITION & PHYSICS", prompt)
            self.assertNotIn("BASEPLATE-INSPIRED RHYTHM", prompt)

    def test_story_environment_uses_script_authored_details_and_live_sky(self):
        root = Path(__file__).resolve().parents[1]
        world = (root / "episodes/ep01-golf-dimples/src/world.tsx").read_text(encoding="utf-8")
        scene = (root / "episodes/ep01-golf-dimples/src/Scene.tsx").read_text(encoding="utf-8")
        # The current renderer builds environments from each shot's asset specifications;
        # legacy WeirdRulesSet/WorkshopSet components are no longer part of this architecture.
        self.assertIn("const ScriptEnvironmentDetails", world)
        self.assertIn("const ScriptPropExtras", world)
        self.assertIn("getShotAssetSpecifications(t)", world)
        self.assertIn("const base = sceneBaseForShot(t);", world)
        self.assertIn("useBackdropPlates", scene)
        self.assertIn("const useBackdrop = Boolean(backdropTexture);", scene)
        self.assertIn("hasAuthoredBackground", scene)

    def test_generated_signage_is_always_disabled(self):
        fallback = build_default_signs({"id": "wr-test-01", "title": "A Door"}, track="weird_rules")
        self.assertFalse(fallback["show_board"])
        self.assertFalse(sanitize_signs({"board_title": "RANDOM TEXT"}, fallback)["show_board"])
        self.assertFalse(sanitize_signs({"show_board": True, "board_title": "EXIT"}, fallback)["show_board"])

    def test_scripted_lift_assets_replace_generic_plinths_and_signboards(self):
        from pathlib import Path
        world = (Path(__file__).resolve().parents[1] / "episodes/ep01-golf-dimples/src/world.tsx").read_text(encoding="utf-8")
        self.assertIn("/elevator|lift|shaft|cabin/", world)
        self.assertIn("/counterweight|concrete slab|concrete block/", world)
        self.assertIn("lift-guide-", world)
        self.assertIn("{isGolfBall && (", world)
        self.assertNotIn("signs.show_board === true", world)


    def test_physics_stage_ground_does_not_force_white_for_every_non_fairway_surface(self):
        from pathlib import Path
        world_source = (Path(__file__).resolve().parents[1] / "episodes/ep01-golf-dimples/src/world.tsx").read_text(encoding="utf-8")
        self.assertIn("(surf.pad || padColorFor(groundStyle))", world_source)
        self.assertNotIn("groundStyle === 'fairway' ? (surf.grassTint || '#6F9D4B') : '#FFFFFF'", world_source)


class CommunityScheduleTests(unittest.TestCase):
    def test_posts_follow_video_release_and_routine(self):
        schedule = build_community_schedule(
            {"title": "A Strange Bridge", "track": "physics"},
            "daily-short",
        )
        self.assertEqual(schedule["routine"]["schedule_utc"], ["0 4 * * *", "0 14 * * *"])
        self.assertEqual(schedule["routine"]["publish_jitter_minutes"], [12, 28])
        self.assertEqual([post["publish_after_release_minutes"] for post in schedule["posts"]], [0, 1440])
        self.assertEqual(len(schedule["posts"][1]["options"]), 4)
        self.assertLessEqual(len(schedule["posts"][1]["question"]), 80)
        self.assertTrue(schedule["manual_scheduling_required"])

    def test_community_schedule_rejects_unknown_routine(self):
        with self.assertRaises(ValueError):
            build_community_schedule({"title": "A Strange Bridge"}, "unknown")

    def test_community_schedule_uses_configured_jitter(self):
        schedule = build_community_schedule(
            {"title": "A Strange Bridge"},
            "daily-short",
            publish_jitter_min=7,
            publish_jitter_max=19,
        )
        self.assertEqual(schedule["routine"]["publish_jitter_minutes"], [7, 19])

    def test_weekly_longform_schedule_is_unchanged(self):
        schedule = build_community_schedule(
            {"title": "A Strange Bridge"},
            "weekly-longform",
        )
        self.assertEqual(schedule["routine"]["schedule_utc"], ["0 4 * * 2,5"])
        self.assertIsNone(schedule["routine"]["publish_jitter_minutes"])


class WorkflowScheduleTests(unittest.TestCase):
    def test_two_daily_short_slots_are_spaced_and_longform_slot_is_avoided(self):
        workflow = Path(".github/workflows/daily-short.yml").read_text(encoding="utf-8")
        cron_lines = re.findall(r'^\s+- cron: "([^"]+)"', workflow, flags=re.MULTILINE)
        self.assertEqual(cron_lines[:2], ["0 4 * * *", "0 14 * * *"])
        self.assertEqual(cron_lines, ["0 4 * * *", "0 14 * * *"])
        self.assertNotIn("github.run_number == 21", workflow)

        longform = Path(".github/workflows/weekly-longform.yml").read_text(encoding="utf-8")
        self.assertNotIn('cron: "0 4 * * 2,5"', longform)


class CharacterHairLockTests(unittest.TestCase):
    def test_kiggy_hair_is_locked_to_golden_blonde_not_green(self):
        import json

        brand = json.loads(Path("brand.json").read_text(encoding="utf-8"))
        self.assertEqual(brand["host"]["colors"]["hair"].upper(), "#F5D245")
        self.assertIn("#F5D245", brand["host"]["hero_marker"])

        chars = Path("episodes/ep01-golf-dimples/src/chars.ts").read_text(encoding="utf-8")
        self.assertIn("hatCol: '#F5D245'", chars)
        self.assertNotIn("hatCol: '#1E6B38'", chars)

        pipkit = Path("episodes/ep01-golf-dimples/src/pipkit.ts").read_text(encoding="utf-8")
        self.assertIn("forbiddenHairColors", pipkit)
        self.assertIn("#1e6b38", pipkit.lower())


if __name__ == "__main__":
    unittest.main()
