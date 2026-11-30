
from difflib import SequenceMatcher

import ctranslate2
from faster_whisper import WhisperModel

from config import (
    WHISPER_MODEL,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
)


def _normalize_word(word):
    return "".join(character for character in word.casefold() if character.isalnum())


def _align_reference_lyrics(reference_lyrics, timed_words):
    reference_words = [
        (line_index, word)
        for line_index, line in enumerate(reference_lyrics)
        for word in line.split()
    ]
    if not reference_words:
        return []

    reference_tokens = [_normalize_word(word) for _, word in reference_words]
    recognized_tokens = [_normalize_word(word.word) for word in timed_words]
    matches = [None] * len(reference_words)

    matcher = SequenceMatcher(
        None,
        reference_tokens,
        recognized_tokens,
        autojunk=False,
    )
    for tag, ref_start, ref_end, word_start, word_end in matcher.get_opcodes():
        if tag == "equal":
            for ref_index, word_index in zip(
                range(ref_start, ref_end),
                range(word_start, word_end),
            ):
                matches[ref_index] = timed_words[word_index]

    lyrics = []
    ref_index = 0
    for line_index, line in enumerate(reference_lyrics):
        words = line.split()
        line_matches = matches[ref_index:ref_index + len(words)]
        anchors = [
            match
            for match in line_matches
            if match is not None and match.end > match.start
        ]
        needs_interpolation = (
            len(anchors) != len(words)
            or any(
                match is None or match.end <= match.start
                for match in line_matches
            )
        )

        if needs_interpolation:
            if not anchors:
                raise ValueError(
                    "Whisper tidak menemukan timestamp yang cocok untuk "
                    f"baris lirik ke-{line_index + 1}: {line}"
                )
            line_start = min(match.start for match in anchors)
            line_end = max(match.end for match in anchors)
            if line_end <= line_start:
                raise ValueError(
                    f"Rentang waktu baris lirik ke-{line_index + 1} tidak valid."
                )
            word_duration = (line_end - line_start) / len(words)

            for word_index, text in enumerate(words):
                start = line_start + word_index * word_duration
                lyrics.append({
                    "start": start,
                    "end": start + word_duration,
                    "text": text,
                    "line_start": word_index == 0,
                })
        else:
            for word_index, (text, match) in enumerate(zip(words, line_matches)):
                lyrics.append({
                    "start": match.start,
                    "end": match.end,
                    "text": text,
                    "line_start": word_index == 0,
                })

        ref_index += len(words)

    return lyrics


def transcribe_audio(audio_path, language, reference_lyrics, manual_words=None):

    ctranslate2.set_log_level(40)

    model = WhisperModel(
        WHISPER_MODEL,
        device=WHISPER_DEVICE,
        compute_type=WHISPER_COMPUTE_TYPE
    )

    segments, info = model.transcribe(
        str(audio_path),
        language=None if language == "auto" else language,
        task="transcribe",
        beam_size=5,
        vad_filter=False,
        condition_on_previous_text=True,
        initial_prompt=" ".join(reference_lyrics),
        word_timestamps=True,
    )

    segments = list(segments)
    timed_words = [
        word
        for segment in segments
        for word in (segment.words or [])
    ]

    if not any(word.end > word.start for word in timed_words):
        raise ValueError(
            "Whisper tidak menghasilkan timestamp kata yang bisa digunakan."
        )

    lyrics = _align_reference_lyrics(reference_lyrics, timed_words)

    for word in manual_words or []:
        lyrics.append({
            "start": word["start"],
            "end": word["end"],
            "text": word["text"],
            "line_start": word.get("line_start", False),
        })

    lyrics.sort(key=lambda word: word["start"])

    return lyrics, info.language
