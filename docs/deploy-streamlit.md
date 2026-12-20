# Website online (Streamlit) dan database

[← Kembali ke README](../README.md)

Versi Streamlit membuat website bisa dibuka siapa saja lewat link, tanpa laptop menyala. Pengunjung memotret daun dengan kamera HP/laptop mereka sendiri.

| | Versi laptop (`4_run_website.py`) | Versi online (`streamlit_app.py`) |
|---|---|---|
| Dibuka dari | Laptop yang menjalankan program | Link, dari HP atau laptop mana saja |
| Kamera | Video live dari webcam laptop | Ambil foto dari kamera pengunjung, atau unggah foto |
| Data pohon, foto, model | File di folder proyek | File yang sama, diambil dari GitHub |
| Database | Tidak ada | Riwayat deteksi dan papan skor |

## File yang dipakai

| File | Isi |
|---|---|
| `streamlit_app.py` | Halaman utama: deteksi, permainan, koleksi, papan skor, statistik |
| `streamlit_kartu.py` | Tampilan kartu pohon, galeri, ikon, kamus istilah |
| `streamlit_permainan.py` | Soal tebak pohon dan album bintang |
| `streamlit_database.py` | Penyimpanan riwayat deteksi dan papan skor |
| `packages.txt` | Library sistem untuk OpenCV di server Streamlit |
| `.streamlit/config.toml` | Warna tema dan batas ukuran unggahan |
| `.streamlit/secrets.toml.example` | Contoh pengaturan alamat database online |

File lama tetap dipakai: `pengaturan.py`, `data_pohon.py`, `data/pohon.json`, `model/best.pt`, dan `static/`.

## Cara kerja database

Data dibagi menjadi dua jenis:

| Data | Disimpan di | Cara mengubah |
|---|---|---|
| Data pohon, foto galeri, model | File di GitHub (`data/pohon.json`, `static/foto/`, `model/best.pt`) | Edit file di laptop, lalu `python upload_github.py --upload` |
| Riwayat deteksi dan papan skor | Database (tabel `riwayat_deteksi` dan `papan_skor`) | Bertambah otomatis saat website dipakai |

Database dipilih otomatis oleh `streamlit_database.py`:
- **Ada pengaturan `[connections.database]` di Secrets** → PostgreSQL online (Supabase). Data permanen.
- **Tidak ada pengaturan** → SQLite, file `data/riwayat.db`. Cocok untuk mencoba di laptop. Di Streamlit Cloud, data SQLite **hilang** setiap aplikasi dimulai ulang, jadi untuk website online gunakan Supabase.

Tabel dibuat otomatis saat website pertama kali dibuka. **Foto pengunjung tidak disimpan**, hanya nama pohon, tingkat keyakinan, sumber foto, waktu, dan nama yang ditulis pemain di papan skor.

---

## Langkah 1. Coba di laptop

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Browser terbuka di **http://localhost:8501**. Database yang dipakai adalah SQLite (`data/riwayat.db`).

## Langkah 2. Upload ke GitHub

```bash
python upload_github.py --upload
```

Pastikan `model/best.pt` ikut terunggah.

## Langkah 3. Siapkan database online (Supabase, gratis)

1. Daftar di https://supabase.com (bisa login dengan akun GitHub).
2. **New project**:
   - Name: `kenali-pohon`
   - Database Password: buat password **hanya huruf dan angka** (tanpa `@`, `#`, `/`, `:`), lalu catat
   - Region: **Southeast Asia (Singapore)** agar dekat dengan Indonesia
3. Tunggu sampai project siap, lalu klik tombol **Connect** di bagian atas.
4. Pilih **Session pooler** (bukan Direct connection), lalu salin alamatnya. Bentuknya:
   ```
   postgresql://postgres.xxxxxxxx:[YOUR-PASSWORD]@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres
   ```
5. Ganti `[YOUR-PASSWORD]` dengan password dari langkah 2 (tanpa tanda kurung siku).

> Harus memakai **Session pooler**. Alamat Direct connection Supabase memakai IPv6 yang tidak bisa dijangkau dari Streamlit Cloud.

Mencoba database online dari laptop (opsional): salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, isi alamatnya, lalu jalankan ulang `streamlit run streamlit_app.py`. File `secrets.toml` tidak ikut diunggah ke GitHub.

## Langkah 4. Deploy di Streamlit Community Cloud (gratis)

1. Buka https://share.streamlit.io dan login dengan akun GitHub.
2. Klik **Create app** → **Deploy a public app from GitHub**.
3. Isi:
   - Repository: `mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya`
   - Branch: `main`
   - Main file path: `streamlit_app.py`
   - App URL: misalnya `kenali-pohon-unesa` (menjadi `kenali-pohon-unesa.streamlit.app`)
4. Klik **Advanced settings**:
   - Python version: **3.11**
   - Secrets: tempel
     ```toml
     [connections.database]
     url = "postgresql://postgres.xxxxxxxx:PASSWORDMU@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres"
     ```
5. Klik **Deploy**. Proses pertama bisa memakan waktu 5–15 menit karena memasang PyTorch.
6. Setelah selesai, buka tab **Statistik** atau **Papan skor**. Di bagian bawah harus tertulis **Database: PostgreSQL online (Supabase)**.

Bagikan link `https://kenali-pohon-unesa.streamlit.app` ke siapa saja.

## Memperbarui website

Ubah file di laptop (misalnya `data/pohon.json` atau foto), lalu:
```bash
python upload_github.py --upload
```
Streamlit Cloud mengambil perubahan dari GitHub secara otomatis. Jika belum berubah, buka aplikasi lalu pilih **Manage app › Reboot app**.

Untuk mengubah alamat database: **Manage app › Settings › Secrets**.

---

## Hal yang perlu diketahui

- **Aplikasi tidur** jika lama tidak dikunjungi. Pengunjung pertama cukup menekan tombol untuk membangunkannya, lalu menunggu sebentar. Buka link beberapa menit sebelum presentasi.
- **Project Supabase gratis dijeda** jika tidak ada aktivitas selama sekitar seminggu. Data tidak hilang: buka dashboard Supabase lalu klik **Resume project**.
- **Kamera** membutuhkan izin browser. Saat diminta, pilih **Izinkan**.
- Server Streamlit gratis hanya memakai CPU dan memori terbatas. Deteksi dilakukan satu per satu, jadi jika banyak pengunjung bersamaan, hasil bisa sedikit tertunda.

## Masalah umum

**`ImportError: libGL.so.1`**
Pastikan file `packages.txt` (isi: `libgl1`) ada di folder utama repository dan sudah terunggah.

**`ModuleNotFoundError`**
Pastikan `requirements.txt` berisi `streamlit`, `sqlalchemy`, dan `psycopg2-binary`, lalu upload ulang. Pastikan Python version 3.11.

**Tulisan "Database belum bisa dibaca" atau "Data tidak tersimpan ke database"**
- Periksa alamat di Secrets: harus **Session pooler** (host berakhiran `pooler.supabase.com`), dan `[YOUR-PASSWORD]` sudah diganti password yang benar.
- Jika password mengandung simbol, ganti password database di Supabase (**Project Settings › Database › Reset database password**) dengan huruf dan angka saja.
- Periksa apakah project Supabase sedang dijeda.

**"This app has gone over its resource limits"**
Buka **Manage app › Reboot app**. Jika sering terjadi, pastikan model yang dipakai `yolov8n` (nano).

**Pemasangan library terlalu lama atau gagal karena ukuran**
Tambahkan baris berikut di bagian **atas** `requirements.txt` agar PyTorch versi CPU (lebih kecil) yang dipasang, lalu upload ulang:
```
--extra-index-url https://download.pytorch.org/whl/cpu
torch
torchvision
```
