import unittest
from types import SimpleNamespace

from core.transcription import _align_reference_lyrics


class AlignReferenceLyricsTests(unittest.TestCase):
    def test_ignores_extra_recognized_words_and_keeps_reference_text(self):
        timed_words = [
            SimpleNamespace(word="I", start=0.0, end=0.4),
            SimpleNamespace(word="sing", start=0.4, end=0.9),
            SimpleNamespace(word="I", start=1.0, end=1.4),
            SimpleNamespace(word="sing", start=1.4, end=1.9),
        ]

        lyrics = _align_reference_lyrics(["I sing"], timed_words)

        self.assertEqual([word["text"] for word in lyrics], ["I", "sing"])
        self.assertEqual(
            [(word["start"], word["end"]) for word in lyrics],
            [(0.0, 0.4), (0.4, 0.9)],
        )

    def test_interpolates_a_line_with_missing_word_timestamps(self):
        timed_words = [
            SimpleNamespace(word="hello", start=0.0, end=1.0),
            SimpleNamespace(word="there", start=1.0, end=1.0),
        ]

        lyrics = _align_reference_lyrics(["hello there"], timed_words)

        self.assertEqual([word["text"] for word in lyrics], ["hello", "there"])
        self.assertEqual(
            [(word["start"], word["end"]) for word in lyrics],
            [(0.0, 0.5), (0.5, 1.0)],
        )
        self.assertEqual(
            [word["line_start"] for word in lyrics],
            [True, False],
        )


if __name__ == "__main__":
    unittest.main()
