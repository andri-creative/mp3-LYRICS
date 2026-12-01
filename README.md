# MP3 Lyrics

[English](README.md) | [Bahasa Indonesia](README.id.md)

MP3 Lyrics transcribes a song with Faster Whisper, aligns the recognized
timestamps with a reference lyric catalog, and displays the lyrics in the
terminal while the song plays.

## Requirements

- Python 3.10 or newer
- macOS (playback currently uses the built-in `afplay` command)
- Internet access on the first run to download the Whisper model

## Setup and usage

1. Clone the repository and enter its folder:

   ```bash
   git clone <repository-url>
   cd mp3-lyrics
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Put your song in the `music/` folder and add its lyrics as described below.
5. Set `MUSIC_FILE` in `config.py` to the song's path, then run:

   ```bash
   python main.py
   ```

On the first run, Faster Whisper downloads the configured model. The program
then plays the selected song and prints its lyrics in time with playback.
By default, an ASCII dancer is also shown beside the lyrics. Its poses follow
estimated beats detected from changes in audio energy. Press `Ctrl+C` to stop.

Set `DANCE_ANIMATION` in `config.py` to enable or disable the animation:

```python
DANCE_ANIMATION = True   # Enabled
# DANCE_ANIMATION = False  # Disabled
```

If beat analysis fails or finds no beats, the program prints a warning and uses
a timer-based dance instead. The visual animation requires an interactive
terminal; lyrics still play without animation otherwise.
When the animation dashboard is active, the current lyric word is highlighted.
Plain lyric mode remains unchanged.

## Adding a song

1. Put the audio file in `music/`, for example `music/my-song.mp3`.
2. Add an entry to `music/lyrics.json`. The JSON key must exactly match the
   audio file name:

   ```json
   {
     "my-song.mp3": {
       "language": "en",
       "lyrics": [
         "First lyric line",
         "Second lyric line"
       ]
     }
   }
   ```

   Keep existing entries in the file when adding another song. Use a valid
   Whisper language code such as `en`, `id`, or `jw`; use `auto` to let Whisper
   detect the language. Each lyric line should be a non-empty string.

3. Select the song in `config.py`:

   ```python
   MUSIC_FILE = "music/my-song.mp3"
   ```

4. Run `python main.py`.

Optional `manual_words` entries can be added to a song's catalog object for
words that need manually specified timestamps. Each entry requires `text`,
`start`, and `end` in seconds, with `end` greater than `start`:

```json
"manual_words": [
  {
    "start": 12.4,
    "end": 13.1,
    "text": "Example",
    "line_start": true
  }
]
```

## GitHub and audio files

The `.gitignore` excludes local audio files, generated `outputs/`, Python
virtual environments, and cache files. Audio is not uploaded by default; add
your own files locally under `music/`. Keep `music/lyrics.json` in the
repository so the catalog is available to collaborators. Only publish lyrics
and audio you have permission to share.

To push the source files to a GitHub repository:

```bash
git status
git add README.md README.id.md CONTRIBUTING.md LICENSE .gitignore config.py core main.py requirements.txt tests music/lyrics.json
git commit -m "Document setup and song catalog"
git push
```

If GitHub has not been configured as a remote yet, add the repository URL
before pushing:

```bash
git remote add origin <repository-url>
git push -u origin main
```

Files already tracked by Git are not removed just because they are added to
`.gitignore`. If an audio file was committed previously and should no longer
be tracked, remove it from the index (this keeps the local file):

```bash
git rm --cached music/my-song.mp3
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.
This project is distributed under the [MIT License](LICENSE).
