
import subprocess
import sys
from pathlib import Path

from config import DEMUCS_MODEL, OUTPUT_DIR


def separate_vocals(audio_path):

    audio_path = Path(audio_path)

    output_dir = Path(OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)

    command = [
        sys.executable,
        "-m", "demucs",
        "--two-stems=vocals",
        "-n", DEMUCS_MODEL,
        "-o", str(output_dir),
        str(audio_path)
    ]

    subprocess.run(
        command,
        check=True
    )

    vocals_path = (
        output_dir
        / DEMUCS_MODEL
        / audio_path.stem
        / "vocals.wav"
    )

    if not vocals_path.exists():
        raise FileNotFoundError("Vocal audio tidak ditemukan.")

    return vocals_path
