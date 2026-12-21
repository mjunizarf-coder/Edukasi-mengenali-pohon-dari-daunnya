# Upload ke GitHub

[← Kembali ke README](../README.md)

Panduan mengunggah proyek ini ke GitHub untuk pertama kali, lalu memperbaruinya.

## Apa saja yang diunggah?

| Diunggah | Tidak diunggah (diatur `.gitignore`) |
|---|---|
| Semua kode `.py`, `templates/`, `static/` | `.env` (berisi API key Roboflow) |
| `data/pohon.json` | `dataset/` (besar, bisa diunduh ulang) |
| `model/best.pt` (sekitar 6 MB) | `hasil_training/`, `runs/` |
| Foto galeri di `static/foto/` | `pilihan_foto/` |
| `README.md`, `docs/`, `LICENSE` | `venv/`, `__pycache__/`, file `.pt` lain |
| `upload_github.py` | `cadangan_github/` (salinan file lama) |

Sebelum upload, pastikan `model/best.pt` sudah ada di folder `model/` agar orang lain bisa langsung menjalankan website.

## Persiapan (sekali saja)

1. **Akun GitHub**: daftar di https://github.com
2. **Pasang Git**: https://git-scm.com/downloads
3. **Buat repository kosong**:
   - Buka https://github.com/new
   - Repository name: `deteksi-pohon-daun`
   - Pilih **Public** (bisa dilihat dosen dan siapa saja) atau **Private**
   - **Jangan** centang "Add a README file", ".gitignore", atau "license", karena semuanya sudah ada di proyek
   - Tekan **Create repository**, lalu salin alamatnya, misalnya `https://github.com/akunmu/deteksi-pohon-daun.git`

## Cara 1: pakai skrip (paling mudah)

Jalankan dari folder proyek:
```bash
python upload_github.py
```

Skrip akan:
1. Menanyakan nama dan email jika Git belum pernah diatur di komputer ini
2. Menanyakan alamat repository GitHub (tempel alamat dari langkah persiapan)
3. Memeriksa bahwa `.env` tidak ikut terunggah dan tidak ada file di atas 100 MB
4. Mengunggah semua file

Saat pertama kali, akan muncul jendela login GitHub di browser. Login dan izinkan akses.

**Memperbarui setelah ada perubahan**: jalankan perintah yang sama. Skrip mendeteksi bahwa proyek sudah pernah diunggah, lalu hanya meminta catatan perubahan.

## Cara 2: perintah Git manual

Upload pertama:
```bash
git config --global user.name "Nama Kamu"
git config --global user.email "email@akun-github.com"

git init
git add .
git commit -m "Versi pertama: deteksi pohon dari daun dengan YOLOv8"
git branch -M main
git remote add origin https://github.com/akunmu/deteksi-pohon-daun.git
git push -u origin main
```

Memperbarui:
```bash
git add .
git commit -m "Tulis apa yang diubah"
git push
```

Periksa file yang akan diunggah sebelum commit:
```bash
git status
```
Pastikan `.env` dan `dataset/` **tidak** ada di daftar.

## Cara 3: GitHub Desktop (tanpa terminal)

1. Pasang GitHub Desktop dari https://desktop.github.com dan login.
2. **File › Add local repository**, pilih folder proyek. Jika diminta, pilih **create a repository**.
3. Tulis ringkasan di kolom **Summary**, tekan **Commit to main**.
4. Tekan **Publish repository**, pilih Public atau Private.
5. Setelah ada perubahan: tulis ringkasan, **Commit**, lalu **Push origin**.

## Setelah upload

- Ganti `USERNAME` di `README.md` dan `docs/` dengan nama akun GitHub-mu agar perintah `git clone` bisa langsung disalin orang lain.
- Bagikan alamat repository ke dosen, misalnya `https://github.com/akunmu/deteksi-pohon-daun`.
- Halaman repository otomatis menampilkan `README.md` sebagai dokumentasi utama.

## Jika API key terlanjur terunggah

Jika file berisi API key pernah terunggah ke repository publik, menghapus filenya saja tidak cukup karena masih tersimpan di riwayat Git. Buat API key baru di Roboflow (**Settings › API Keys**), hapus key lama, lalu simpan key baru di `.env`.
