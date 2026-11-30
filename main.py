
import json
import time
import subprocess
from pathlib import Path

from config import MUSIC_FILE
from core.transcription import transcribe_audio


def load_track_metadata(audio_path):

    catalog_path = audio_path.parent / "lyrics.json"

    if not catalog_path.is_file():
        raise FileNotFoundError(
            f"Katalog lirik belum ada: {catalog_path}."
        )

    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Format JSON tidak valid di {catalog_path}: {error}"
        ) from error

    if not isinstance(catalog, dict):
        raise ValueError(f"Isi {catalog_path} harus berupa objek JSON.")

    metadata = catalog.get(audio_path.name)
    if not isinstance(metadata, dict):
        raise ValueError(
            f"Lirik untuk {audio_path.name} tidak ditemukan di {catalog_path}."
        )

    language = metadata.get("language")
    lyrics = metadata.get("lyrics")
    manual_words = metadata.get("manual_words", [])

    if not isinstance(language, str) or not language.strip():
        raise ValueError(
            f"Metadata {audio_path.name} harus memiliki bahasa, misalnya 'jw'."
        )

    if (
        not isinstance(lyrics, list)
        or not lyrics
        or any(not isinstance(line, str) or not line.strip() for line in lyrics)
    ):
        raise ValueError(
            f"Metadata {audio_path.name} harus memiliki daftar lirik per baris."
        )

    if not isinstance(manual_words, list) or any(
        not isinstance(word, dict)
        or not isinstance(word.get("text"), str)
        or not word["text"].strip()
        or not isinstance(word.get("start"), (int, float))
        or isinstance(word.get("start"), bool)
        or not isinstance(word.get("end"), (int, float))
        or isinstance(word.get("end"), bool)
        or word["start"] < 0
        or word["end"] <= word["start"]
        for word in manual_words
    ):
        raise ValueError(
            f"Setiap manual_words untuk {audio_path.name} harus memiliki "
            "text, start, dan end yang valid."
        )

    return language.strip(), lyrics, manual_words


def play_with_lyrics(audio_path, lyrics):

    player = subprocess.Popen(["afplay", str(audio_path)])
    start_time = time.monotonic()

    title = audio_path.stem.replace("_", " ").upper()
    print("\n=============================================")
    # print(f"{title:^45}")
    print(f"{'LYRICS IN MOTION':^45}")
    print("=============================================")

    word_index = 0
    character_index = 0
    word_started = False
    previous_end = 0.0
    playback_stopped = False

    try:

        while player.poll() is None:
            current_time = time.monotonic() - start_time

            while word_index < len(lyrics):
                lyric = lyrics[word_index]
                text = lyric["text"]

                if not word_started:
                    if current_time < lyric["start"]:
                        break

                    if (
                        lyric.get("line_start")
                        or word_index == 0
                        or lyric["start"] - previous_end > 0.8
                    ):
                        print("\n", end="")
                    else:
                        print(" ", end="")

                    word_started = True

                character_interval = (
                    max(lyric["end"] - lyric["start"], 0) / len(text)
                )
                character_time = (
                    lyric["start"] + character_index * character_interval
                )

                if current_time < character_time:
                    break

                print(text[character_index], end="", flush=True)
                character_index += 1

                if character_index == len(text):
                    previous_end = lyric["end"]
                    word_index += 1
                    character_index = 0
                    word_started = False

            time.sleep(0.01)

    except KeyboardInterrupt:

        print("\n[INFO] Playback stopped.")
        playback_stopped = True

        player.terminate()

    finally:
        if player.poll() is None:
            player.terminate()
            try:
                player.wait(timeout=2)
            except subprocess.TimeoutExpired:
                player.kill()
                player.wait()

    title = "PLAYBACK STOPPED" if playback_stopped else "THANKS FOR LISTENING"
    print("\n")
    print("=============================================")
    print(f"{title:^45}")
    print("=============================================\n")

def main():

    audio_path = Path(MUSIC_FILE)
    if not audio_path.is_file():
        print(f"[ERROR] File lagu tidak ditemukan: {audio_path}")
        return

    try:
        language, reference_lyrics, manual_words = load_track_metadata(audio_path)
        lyrics, _ = transcribe_audio(
            audio_path,
            language,
            reference_lyrics,
            manual_words,
        )
    except (OSError, ValueError) as error:
        print(f"[ERROR] {error}")
        return

    if not lyrics:

        print("[ERROR] No lyrics detected.")
        return

    play_with_lyrics(audio_path, lyrics)


if __name__ == "__main__":
    main()
