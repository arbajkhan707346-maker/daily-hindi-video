from datetime import date
import unittest

from src.generate_short import (
    EPISODES,
    MAX_DURATION_SECONDS,
    MIN_DURATION_SECONDS,
    TARGET_SECONDS,
    audio_tempo,
    check_duration,
    episode_for_day,
)


class GenerateShortTests(unittest.TestCase):
    def test_episode_selection_is_repeatable_and_rotates(self):
        first_day = date(2026, 12, 18)
        self.assertIs(episode_for_day(first_day), episode_for_day(first_day))
        self.assertIsNot(episode_for_day(first_day), episode_for_day(date(2026, 12, 19)))
        self.assertEqual(len(EPISODES), 12)

    def test_duration_guard_accepts_shorts_and_rejects_out_of_range(self):
        check_duration(MIN_DURATION_SECONDS)
        check_duration(MAX_DURATION_SECONDS)
        for duration in (MIN_DURATION_SECONDS - 0.1, MAX_DURATION_SECONDS + 0.1):
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                check_duration(duration)

    def test_audio_tempo_keeps_supported_narration_in_short_range(self):
        tempo = audio_tempo(TARGET_SECONDS)
        self.assertEqual(tempo, 1.0)
        for raw_duration in (37.0, 45.0, 60.0, 67.0):
            with self.subTest(raw_duration=raw_duration):
                output_duration = raw_duration / audio_tempo(raw_duration)
                self.assertGreaterEqual(output_duration, MIN_DURATION_SECONDS)
                self.assertLessEqual(output_duration, MAX_DURATION_SECONDS)
        for raw_duration in (36.9, 67.1):
            with self.subTest(raw_duration=raw_duration), self.assertRaises(ValueError):
                audio_tempo(raw_duration)


if __name__ == "__main__":
    unittest.main()
