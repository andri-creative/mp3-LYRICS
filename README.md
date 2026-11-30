# MP3 Lyrics

## English

MP3 Lyrics transcribes a song with Faster Whisper, aligns the recognized
timestamps with a reference lyric catalog, and displays the lyrics in the
terminal while the song plays.

### Requirements

- Python 3.10 or newer
- macOS (playback currently uses the built-in `afplay` command)
- Internet access on the first run to download the Whisper model

### Setup and usage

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
Press `Ctrl+C` to stop.

### Adding a song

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

### GitHub and audio files

The `.gitignore` in this repository excludes local audio files, generated
`outputs/`, Python virtual environments, and cache files. Audio is not
uploaded by default; each user should add their own files locally under
`music/`. Keep `music/lyrics.json` in the repository so the catalog structure
and entries are available to collaborators. Only publish lyrics and audio you
have permission to share.

To push the source files to a GitHub repository:

```bash
git status
git add README.md .gitignore config.py core main.py requirements.txt tests music/lyrics.json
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

## Bahasa Indonesia

MP3 Lyrics mentranskripsikan lagu menggunakan Faster Whisper, mencocokkan
timestamp hasil pengenalan dengan katalog lirik, lalu menampilkan lirik di
terminal saat lagu diputar.

### Persyaratan

- Python 3.10 atau yang lebih baru
- macOS (pemutaran saat ini menggunakan perintah bawaan `afplay`)
- Koneksi internet saat pertama kali dijalankan untuk mengunduh model Whisper

### Instalasi dan penggunaan

1. Clone repositori lalu masuk ke foldernya:

   ```bash
   git clone <repository-url>
   cd mp3-lyrics
   ```

2. Buat dan aktifkan virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Instal dependensi:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Letakkan lagu di folder `music/` dan tambahkan liriknya seperti petunjuk di
   bawah.
5. Atur `MUSIC_FILE` di `config.py` sesuai path lagu, kemudian jalankan:

   ```bash
   python main.py
   ```

Pada penggunaan pertama, Faster Whisper akan mengunduh model yang dipilih.
Program lalu memutar lagu dan menampilkan lirik mengikuti waktu pemutaran.
Tekan `Ctrl+C` untuk berhenti.

### Cara menambahkan lagu

1. Letakkan file audio di folder `music/`, misalnya `music/lagu-saya.mp3`.
2. Tambahkan entri ke `music/lyrics.json`. Nama key JSON harus sama persis
   dengan nama file audio:

   ```json
   {
     "lagu-saya.mp3": {
       "language": "id",
       "lyrics": [
         "Baris lirik pertama",
         "Baris lirik kedua"
       ]
     }
   }
   ```

   Jangan menghapus entri lagu lain yang sudah ada. Gunakan kode bahasa Whisper
   seperti `en`, `id`, atau `jw`; gunakan `auto` agar bahasa dideteksi otomatis.
   Setiap baris lirik harus berupa teks dan tidak boleh kosong.

3. Pilih lagu di `config.py`:

   ```python
   MUSIC_FILE = "music/lagu-saya.mp3"
   ```

4. Jalankan `python main.py`.

Jika ada kata yang timestamp-nya perlu ditentukan secara manual, tambahkan
`manual_words` pada objek lagu. Setiap entri harus memiliki `text`, `start`,
dan `end` dalam satuan detik, dengan nilai `end` lebih besar daripada `start`:

```json
"manual_words": [
  {
    "start": 12.4,
    "end": 13.1,
    "text": "Contoh",
    "line_start": true
  }
]
```

### GitHub dan file audio

File `.gitignore` di repositori ini mengecualikan file audio lokal, folder
hasil proses `outputs/`, virtual environment Python, dan file cache. Audio
secara default tidak diunggah; setiap pengguna perlu menambahkan file audio
sendiri secara lokal ke folder `music/`. Simpan `music/lyrics.json` di
repositori agar struktur dan entri katalog tersedia untuk kolaborator.
Pastikan hanya membagikan lirik dan audio yang memang boleh Anda bagikan.

Untuk mengunggah file sumber ke repositori GitHub:

```bash
git status
git add README.md .gitignore config.py core main.py requirements.txt tests music/lyrics.json
git commit -m "Document setup and song catalog"
git push
```

Jika remote GitHub belum dikonfigurasi, tambahkan URL repositori sebelum
melakukan push:

```bash
git remote add origin <repository-url>
git push -u origin main
```

File yang sudah dilacak Git tidak otomatis berhenti dilacak setelah
dimasukkan ke `.gitignore`. Jika file audio pernah di-commit dan sekarang
ingin dikeluarkan dari pelacakan Git, jalankan perintah berikut (file lokal
tetap ada):

```bash
git rm --cached music/lagu-saya.mp3
```
