# Contributing

Thanks for your interest in improving MP3 Lyrics.

## How to contribute

1. Fork the repository and create a branch for your change.
2. Keep changes focused and follow the existing Python style.
3. Run the tests before opening a pull request:

   ```bash
   python -m unittest discover -s tests
   ```

4. Open a pull request with a clear description of the change and any relevant
   test results.

## Audio and lyrics

Do not add copyrighted audio or lyrics unless you have permission to
redistribute them. Local audio files and generated output are excluded by
`.gitignore`; keep test fixtures small and synthetic where possible.

By submitting a contribution, you agree that it may be distributed under the
project's [MIT License](LICENSE).
