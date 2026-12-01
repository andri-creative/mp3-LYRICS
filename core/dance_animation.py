import math
import textwrap
from bisect import bisect_right

import av
import numpy as np


_SAMPLE_RATE = 11025
_WINDOW_SECONDS = 0.05
_MIN_BEAT_INTERVAL = 0.22
_FALLBACK_FRAME_SECONDS = 0.18

DANCE_FRAMES = (
    ("  o  ", " / \\ ", " / \\ "),
    (" \\o/ ", "     ", " / \\ "),
    ("  o  ", " ___ ", " / \\ "),
    ("  o/ ", " /   ", " / \\ "),
    (" (•_•)", "<)   )╯", " /   \\"),
    (" (•_•)", "\\(   (>", " /   \\"),
    ("\\(•_•)/", " (   )", " /   \\"),
    (" (•_•)", "<)   )╯", " /   \\"),
)


class BeatAnalysisError(ValueError):
    """Raised when an audio file cannot be analyzed for dance beats."""


def _pick_beat_times(energy_levels, window_seconds=_WINDOW_SECONDS):
    if len(energy_levels) < 3:
        return []

    energies = np.asarray(energy_levels, dtype=np.float32)
    onset_strength = np.maximum(energies[1:] - energies[:-1], 0)
    if not np.any(onset_strength):
        return []

    threshold = max(
        float(np.percentile(onset_strength, 70)),
        float(onset_strength.mean()) * 1.1,
    )
    candidates = [
        index + 1
        for index in range(1, len(onset_strength) - 1)
        if onset_strength[index] >= threshold
        and onset_strength[index] > onset_strength[index - 1]
        and onset_strength[index] >= onset_strength[index + 1]
    ]

    min_gap = max(1, round(_MIN_BEAT_INTERVAL / window_seconds))
    selected = []
    for candidate in sorted(
        candidates,
        key=lambda index: onset_strength[index],
        reverse=True,
    ):
        if all(abs(candidate - existing) >= min_gap for existing in selected):
            selected.append(candidate)

    return [round(index * window_seconds, 6) for index in sorted(selected)]


def analyze_beats(audio_path):
    """Estimate prominent rhythmic onsets from a mono audio energy profile."""
    samples_per_window = round(_SAMPLE_RATE * _WINDOW_SECONDS)
    energy_levels = []
    pending_samples = np.empty(0, dtype=np.float32)

    def collect_energy(frame):
        nonlocal pending_samples
        samples = frame.to_ndarray().reshape(-1)
        if pending_samples.size:
            samples = np.concatenate((pending_samples, samples))

        usable_samples = len(samples) // samples_per_window * samples_per_window
        if usable_samples:
            windows = samples[:usable_samples].reshape(
                -1,
                samples_per_window,
            )
            energy_levels.extend(
                np.sqrt(np.mean(np.square(windows), axis=1)).tolist()
            )
        pending_samples = samples[usable_samples:]

    try:
        with av.open(str(audio_path)) as container:
            if not container.streams.audio:
                raise BeatAnalysisError("File audio tidak memiliki track audio.")

            resampler = av.AudioResampler(
                format="fltp",
                layout="mono",
                rate=_SAMPLE_RATE,
            )
            for frame in container.decode(audio=0):
                for resampled_frame in resampler.resample(frame):
                    collect_energy(resampled_frame)
            for resampled_frame in resampler.resample(None):
                collect_energy(resampled_frame)

    except BeatAnalysisError:
        raise
    except (OSError, av.error.FFmpegError) as error:
        raise BeatAnalysisError(
            f"Audio tidak dapat dianalisis untuk beat: {error}"
        ) from error

    return _pick_beat_times(energy_levels)


def dance_frame_at(playback_time, beat_times):
    """Return a dance pose selected by the latest beat or a timer fallback."""
    playback_time = max(playback_time, 0)
    if beat_times:
        frame_index = bisect_right(beat_times, playback_time)
    else:
        frame_index = math.floor(playback_time / _FALLBACK_FRAME_SECONDS)
    return DANCE_FRAMES[frame_index % len(DANCE_FRAMES)]


def _highlight_wrapped_line(line, line_index, source_start, highlighted_word):
    if highlighted_word is None or highlighted_word[0] != line_index:
        return line

    _, highlight_start, highlight_end = highlighted_word
    visible_start = max(source_start, highlight_start)
    visible_end = min(source_start + len(line), highlight_end)
    if visible_start >= visible_end:
        return line

    local_start = visible_start - source_start
    local_end = visible_end - source_start
    return (
        f"{line[:local_start]}\033[1;36m"
        f"{line[local_start:local_end]}\033[0m"
        f"{line[local_end:]}"
    )


def render_dance_screen(
    lyric_lines,
    frame,
    width=100,
    height=24,
    status_message=None,
    highlighted_word=None,
):
    dancer_width = max(len(line) for line in frame)
    dancer_column = max(1, (width - dancer_width) // 2)
    lyric_width = max(1, dancer_column - 2)

    wrapped_lines = []
    for line_index, line in enumerate(lyric_lines):
        if not line:
            wrapped_lines.append((line_index, 0, ""))
            continue

        source_start = 0
        for wrapped_line in textwrap.wrap(line, width=lyric_width):
            source_start = line.find(wrapped_line, source_start)
            wrapped_lines.append((line_index, source_start, wrapped_line))
            source_start += len(wrapped_line)

    header = ["LYRICS IN MOTION".center(min(width, 70), "="), ""]
    if status_message:
        header.append(status_message[:width])
    else:
        header.append("")

    visible_rows = max(1, height - len(header))
    wrapped_lines = wrapped_lines[-visible_rows:]
    if len(wrapped_lines) < min(len(frame), visible_rows):
        wrapped_lines.extend(
            [(0, 0, "")] * (min(len(frame), visible_rows) - len(wrapped_lines))
        )
    first_dancer_row = max(0, (len(wrapped_lines) - len(frame)) // 2)
    rows = header

    for index, (line_index, source_start, line) in enumerate(wrapped_lines):
        dancer_index = index - first_dancer_row
        dancer_line = (
            frame[dancer_index]
            if 0 <= dancer_index < len(frame)
            else ""
        )
        rendered_line = _highlight_wrapped_line(
            line,
            line_index,
            source_start,
            highlighted_word,
        )
        rows.append(
            f"{rendered_line}"
            f"{' ' * (dancer_column - len(line))}{dancer_line}"
        )

    return "\n".join(rows)
