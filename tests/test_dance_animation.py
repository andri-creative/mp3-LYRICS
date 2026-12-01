import io
import os
import unittest
from unittest.mock import patch

from core.dance_animation import (
    BeatAnalysisError,
    DANCE_FRAMES,
    _pick_beat_times,
    dance_frame_at,
    render_dance_screen,
)
from main import play_with_lyrics


class _FakeStdout(io.StringIO):
    def __init__(self, is_terminal):
        super().__init__()
        self.is_terminal = is_terminal

    def isatty(self):
        return self.is_terminal


class _FakePlayer:
    def __init__(self, polls):
        self.polls = iter(polls)
        self.last_poll = 0

    def poll(self):
        self.last_poll = next(self.polls, self.last_poll)
        return self.last_poll

    def terminate(self):
        pass


class DanceAnimationTests(unittest.TestCase):
    def test_finds_rhythmic_energy_rises(self):
        energy_levels = [1.0] * 24
        for index in (4, 12, 20):
            energy_levels[index] = 5.0

        self.assertEqual(
            _pick_beat_times(energy_levels),
            [0.2, 0.6, 1.0],
        )

    def test_changes_pose_on_beats_and_uses_timer_without_beats(self):
        self.assertEqual(dance_frame_at(0.49, [0.5, 1.0]), DANCE_FRAMES[0])
        self.assertEqual(dance_frame_at(0.5, [0.5, 1.0]), DANCE_FRAMES[1])
        self.assertEqual(dance_frame_at(1.0, [0.5, 1.0]), DANCE_FRAMES[2])
        self.assertEqual(dance_frame_at(0.2, []), DANCE_FRAMES[1])

    def test_renders_added_dance_poses_without_callout_text(self):
        for frame in DANCE_FRAMES[4:]:
            with self.subTest(frame=frame):
                screen = render_dance_screen(["Lirik"], frame, width=100)
                self.assertIn("•_•", screen)
                for callout in ("Musik!", "Asik!", "Tarikk!", "Goyang!"):
                    self.assertNotIn(callout, screen)

    def test_renders_active_word_highlight(self):
        screen = render_dance_screen(
            ["Baris kata aktif"],
            DANCE_FRAMES[0],
            width=80,
            highlighted_word=(0, 6, 10),
        )

        self.assertIn("Baris \033[1;36mkata\033[0m aktif", screen)

    def test_highlights_active_word_when_it_wraps(self):
        screen = render_dance_screen(
            ["A VeryLongWord"],
            DANCE_FRAMES[0],
            width=28,
            highlighted_word=(0, 2, 14),
        )

        self.assertEqual(screen.count("\033[1;36m"), 2)

    def test_removes_vertical_center_line_from_all_dance_poses(self):
        for frame in DANCE_FRAMES:
            with self.subTest(frame=frame):
                screen = render_dance_screen(["Lirik"], frame, width=100)
                self.assertNotIn("|", screen)

    def test_renders_lyrics_and_dancer_in_separate_columns(self):
        screen = render_dance_screen(
            ["Baris satu", "Baris dua", "Baris tiga"],
            DANCE_FRAMES[1],
            width=60,
            height=12,
        )

        self.assertIn("Baris satu", screen)
        self.assertIn("Baris tiga", screen)
        self.assertIn("\\o/", screen)
        self.assertNotIn("|", screen)

    def test_centers_dancer_without_vertical_separator(self):
        screen = render_dance_screen(["Hai"], DANCE_FRAMES[1], width=100)
        lyric_row = next(line for line in screen.splitlines() if "Hai" in line)

        self.assertTrue(lyric_row.startswith("Hai"))
        self.assertGreaterEqual(lyric_row.index("\\o/"), 47)
        self.assertNotIn("|", lyric_row)

    def test_disabled_animation_keeps_plain_lyric_output(self):
        stdout = _FakeStdout(is_terminal=True)
        player = _FakePlayer([None, None, 0])

        with (
            patch("main.sys.stdout", stdout),
            patch("main.subprocess.Popen", return_value=player),
            patch("main.analyze_beats") as analyze,
            patch("main.time.monotonic", side_effect=[0, 0, 0.05]),
            patch("main.time.sleep"),
        ):
            play_with_lyrics(
                "song.mp3",
                [{"text": "Hi", "start": 0, "end": 0.1}],
                dance_animation=False,
            )

        analyze.assert_not_called()
        self.assertIn("Hi", stdout.getvalue())
        self.assertNotIn("\033[", stdout.getvalue())

    def test_enabled_animation_analyzes_audio_and_draws_dashboard(self):
        stdout = _FakeStdout(is_terminal=True)
        player = _FakePlayer([None, None, 0])

        with (
            patch("main.sys.stdout", stdout),
            patch("main.subprocess.Popen", return_value=player),
            patch("main.analyze_beats", return_value=[0.0]) as analyze,
            patch("main.time.monotonic", side_effect=[0, 0, 0.05]),
            patch("main.time.sleep"),
            patch(
                "main.shutil.get_terminal_size",
                return_value=os.terminal_size((80, 24)),
            ),
        ):
            play_with_lyrics(
                "song.mp3",
                [{"text": "Hi", "start": 0, "end": 0.1}],
                dance_animation=True,
            )

        analyze.assert_called_once_with("song.mp3")
        self.assertIn("Hi", stdout.getvalue())
        self.assertIn("\033[1;36mH\033[0m", stdout.getvalue())
        self.assertIn("\\o/", stdout.getvalue())

    def test_analysis_failure_displays_timed_fallback_notice(self):
        stdout = _FakeStdout(is_terminal=True)
        player = _FakePlayer([None, 0])

        with (
            patch("main.sys.stdout", stdout),
            patch("main.subprocess.Popen", return_value=player),
            patch(
                "main.analyze_beats",
                side_effect=BeatAnalysisError("Audio tidak terbaca"),
            ),
            patch("main.time.monotonic", side_effect=[0, 0]),
            patch("main.time.sleep"),
            patch(
                "main.shutil.get_terminal_size",
                return_value=os.terminal_size((80, 24)),
            ),
        ):
            play_with_lyrics("song.mp3", [], dance_animation=True)

        self.assertIn("Audio tidak terbaca", stdout.getvalue())
        self.assertIn("gerakan bertimer", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
