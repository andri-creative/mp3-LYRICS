# MP3 Lyrics

[English](README.md) | [Bahasa Indonesia](README.id.md)

MP3 Lyrics mentranskripsikan lagu menggunakan Faster Whisper, mencocokkan
timestamp hasil pengenalan dengan katalog lirik, lalu menampilkan lirik di
terminal saat lagu diputar.

## Persyaratan

- Python 3.10 atau yang lebih baru
- macOS (pemutaran saat ini menggunakan perintah bawaan `afplay`)
- Koneksi internet saat pertama kali dijalankan untuk mengunduh model Whisper

## Instalasi dan penggunaan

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
Secara default, penari ASCII juga ditampilkan di samping lirik. Gerakannya
mengikuti perkiraan beat dari perubahan energi audio. Tekan `Ctrl+C` untuk
berhenti.

Atur `DANCE_ANIMATION` di `config.py` untuk mengaktifkan atau menonaktifkan
animasi:

```python
DANCE_ANIMATION = True   # Aktif
# DANCE_ANIMATION = False  # Nonaktif
```

Jika beat tidak dapat dianalisis atau tidak terdeteksi, program memberi
peringatan dan animasi memakai tempo bertimer. Animasi visual memerlukan
terminal interaktif; tanpa itu lirik tetap tampil tanpa animasi.
Saat dashboard animasi aktif, kata yang sedang dinyanyikan disorot.
Mode lirik biasa tidak berubah.

## Cara menambahkan lagu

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

## GitHub dan file audio

File `.gitignore` mengecualikan file audio lokal, folder hasil proses
`outputs/`, virtual environment Python, dan file cache. Audio secara default
tidak diunggah; tambahkan file audio sendiri secara lokal ke folder `music/`.
Simpan `music/lyrics.json` di repositori agar katalog tersedia untuk
kolaborator. Pastikan hanya membagikan lirik dan audio yang memang boleh Anda
bagikan.

Untuk mengunggah file sumber ke repositori GitHub:

```bash
git status
git add README.md README.id.md CONTRIBUTING.md LICENSE .gitignore config.py core main.py requirements.txt tests music/lyrics.json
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

## Kontribusi

Lihat [CONTRIBUTING.md](CONTRIBUTING.md) untuk panduan kontribusi.
Proyek ini menggunakan [Lisensi MIT](LICENSE).
