import re
import unittest
from pathlib import Path

from scripts.generate_community_posts import build_community_schedule
from scripts.generate_episode import build_fallback_hook, build_story_fallback, valid_opening_hook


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


class CommunityScheduleTests(unittest.TestCase):
    def test_posts_follow_video_release_and_routine(self):
        schedule = build_community_schedule(
            {"title": "A Strange Bridge", "track": "physics"},
            "daily-short",
        )
        self.assertEqual(schedule["routine"]["schedule_utc"], ["0 0 * * *", "0 8 * * *", "0 16 * * *"])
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
        self.assertEqual(schedule["routine"]["schedule_utc"], ["0 4 * * 2,3"])
        self.assertIsNone(schedule["routine"]["publish_jitter_minutes"])


class WorkflowScheduleTests(unittest.TestCase):
    def test_three_daily_short_slots_are_spaced_and_longform_slot_is_avoided(self):
        workflow = Path(".github/workflows/daily-short.yml").read_text(encoding="utf-8")
        cron_lines = re.findall(r'^\s+- cron: "([^"]+)"', workflow, flags=re.MULTILINE)
        self.assertEqual(cron_lines, ["0 0 * * *", "0 8 * * *", "0 16 * * *"])

        longform = Path(".github/workflows/weekly-longform.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "0 4 * * 2,3"', longform)


if __name__ == "__main__":
    unittest.main()
