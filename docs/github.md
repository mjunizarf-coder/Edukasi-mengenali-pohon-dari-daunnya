# Menyiapkan repositori dan Streamlit

[Kembali ke panduan utama](../README.md)

## Mengembangkan proyek

Mulai dari [repositori utama](https://github.com/mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya) agar riwayat perubahan tetap tersambung.

```bash
git clone https://github.com/mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya.git
cd Edukasi-mengenali-pohon-dari-daunnya
git switch -c perubahan-daun
```

Ikuti panduan instalasi di README, lalu jalankan pengujian sebelum membuat commit.

```bash
python -m unittest discover -s tests -v
git status --short
git add README.md docs/
git diff --cached --stat
```

Contoh tersebut hanya menyiapkan perubahan dokumentasi. Tambahkan berkas lain sesuai kebutuhan. Periksa agar `.env`, `.streamlit/secrets.toml`, `data/riwayat.db` dan data mentah tetap di luar commit. Pertahankan `model/best.pt` agar aplikasi dapat dijalankan setelah klona.

```bash
git commit -m "Perbarui dokumentasi pengamatan daun"
git push -u origin perubahan-daun
```

Buka pull request dari cabang kerja ke cabang utama. Tinjau perbedaan dan hasil pengujian GitHub Actions sebelum menggabungkan perubahan.

## Streamlit

Jalankan `python -m streamlit run streamlit_app.py` dari folder utama. Di layanan hosting yang mendukung Streamlit, gunakan `streamlit_app.py` sebagai berkas utama, Python 3.12, dan pasang dependensi dari `requirements.txt`. Paket Linux untuk OpenCV tercantum di `packages.txt`. Sediakan penyimpanan dan memori yang cukup untuk PyTorch. Kamera pengunjung memerlukan izin browser dan biasanya HTTPS atau localhost.

SQLite otomatis membuat `data/riwayat.db` untuk riwayat dan papan skor. Data di server dengan penyimpanan sementara bisa hilang ketika server dibuat ulang. Untuk PostgreSQL, ikuti struktur [secrets.toml.example](../.streamlit/secrets.toml.example) dan masukkan URL koneksi melalui pengaturan rahasia layanan. Di laptop, simpan konfigurasi lokal di `.streamlit/secrets.toml`. Hindari memasukkan kredensial ke kode.

Aplikasi mencatat waktu, kelas, keyakinan, sumber foto, serta nama dan skor yang disimpan pemain. Foto tidak dimasukkan ke database. Saat menguji, gunakan nama samaran.

## Catatan migrasi

Empat perintah bernomor dan `streamlit_app.py` tetap ada. Modul internal pindah ke `daun/`. Skrip lama yang memasang ulang Streamlit dan menulis ulang proyek sebelum mengunggah tidak disertakan. Gunakan Git untuk mengelola versi. Untuk memperbarui foto, lihat [panduan galeri](data-pohon.md).

Simpan arsip asli jika ingin mempertahankan hasil eksperimen, database, rahasia, dan kandidat foto lama. Untuk melanjutkan skor lokal, hentikan aplikasi lama dan salin `data/riwayat.db` milikmu ke folder `data/` yang masih kosong dari database sebelum membuka Streamlit.
