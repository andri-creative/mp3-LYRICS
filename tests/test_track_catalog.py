import json
import tempfile
import unittest
from pathlib import Path

from main import load_track_metadata


class LoadTrackMetadataTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.audio_path = Path(self.temp_dir.name) / "song.mp3"
        catalog = {
            "song.mp3": {
                "language": " en ",
                "lyrics": ["Line one", "Line two"],
            }
        }
        (self.audio_path.parent / "lyrics.json").write_text(
            json.dumps(catalog),
            encoding="utf-8",
        )

    def test_loads_metadata_for_the_selected_audio_filename(self):
        self.assertEqual(
            load_track_metadata(self.audio_path),
            ("en", ["Line one", "Line two"], []),
        )

    def test_reports_when_selected_track_is_missing_from_catalog(self):
        with self.assertRaisesRegex(ValueError, "missing.mp3"):
            load_track_metadata(self.audio_path.with_name("missing.mp3"))


if __name__ == "__main__":
    unittest.main()
