"""“Hey Wield, open browse and media”: opening studios by voice."""

import unittest

from backend.studios.voice_open import open_studio_events, phrases_for


class VoiceOpenTests(unittest.TestCase):

    def test_names_with_and_without_studio(self):
        self.assertEqual(phrases_for("Presentation Studio"),
                         ["open presentation", "open presentation studio"])
        self.assertEqual(phrases_for("Browse & Media Studio"),
                         ["open browse and media", "open browse and media studio"])
        self.assertEqual(phrases_for("My Cooking"), ["open my cooking", "open my cooking studio"])

    def test_events_open_the_right_studio_and_wield_itself(self):
        events = open_studio_events(["Gesture Studio"])
        by_phrase = {e["gesture"]: e["value"] for e in events}
        self.assertEqual(by_phrase["🎤 open gesture"], "Gesture Studio")
        self.assertIsNone(by_phrase["🎤 open wield"])
        self.assertTrue(all(e["action"] == "OpenStudio" for e in events))

    def test_never_steals_an_existing_command(self):
        events = open_studio_events(["YouTube"], taken=["open youtube"])
        phrases = [e["gesture"] for e in events]
        self.assertNotIn("🎤 open youtube", phrases)
        self.assertIn("🎤 open youtube studio", phrases)

    def test_no_duplicates_and_long_names_skipped(self):
        events = open_studio_events(["Coding Studio", "Coding Studio",
                                     "A Very Long Studio Name For Things"])
        phrases = [e["gesture"] for e in events]
        self.assertEqual(len(phrases), len(set(phrases)))
        self.assertFalse(any("very long" in p for p in phrases))


if __name__ == "__main__":
    unittest.main()
