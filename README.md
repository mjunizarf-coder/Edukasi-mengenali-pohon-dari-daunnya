# Kenali Pohon dari Daunnya

Sistem deteksi dan klasifikasi jenis pohon berdasarkan bentuk daun menggunakan **YOLOv8**, dilengkapi website edukasi interaktif. Sistem ini dibuat untuk pohon-pohon di **Lab Merdeka Universitas Negeri Surabaya (belakang Rektorat)**.

Dekatkan satu helai daun ke kamera. Sistem mengenali pohonnya, mengajak pengguna menebak lewat permainan singkat, lalu membuka kartu pohon lengkap: nama latin, klasifikasi, asal, habitat, ciri daun, bunga, buah dan biji, cara berkembang biak, manfaat, dan galeri foto.

---

## Fitur

- **Deteksi real-time** dari webcam, atau dari foto yang diunggah
- **14 jenis pohon**: angsana, bakau hitam, glodokan, jati, kelengkeng, kupu-kupu, matoa, melati tempel, melinjo, nangka, pisang, sawo, sirsak, tabebuya ungu
- **Permainan "tebak pohon misteri"**: 3 soal tentang ciri daun sebelum nama pohon dibuka, ditambah 2 soal bonus dan album bintang
- **Kartu pohon** dengan galeri foto (pohon, daun, bunga, buah) dan 5 tab informasi
- **Kamus istilah daun** bergambar (jenis, bentuk, tepi daun)
- **Data edukasi terpisah** di `data/pohon.json`: bisa diubah tanpa training ulang
- **Versi website online (Streamlit)** yang bisa dibuka lewat link, lengkap dengan papan skor dan statistik deteksi di database

<!-- Tangkapan layar: simpan di docs/gambar/ dengan nama permainan.jpg, kartu.jpg, koleksi.jpg,
     lalu tulis di sini, contoh: ![Permainan tebak pohon](docs/gambar/permainan.jpg) -->


---

## Mulai cepat

Butuh **Python 3.10 atau 3.11** dan **Git**. Untuk detail tiap langkah, lihat [docs/instalasi.md](docs/instalasi.md).

```bash
# 1. Ambil kode
git clone https://github.com/USERNAME/deteksi-pohon-daun.git
cd deteksi-pohon-daun

# 2. Buat lingkungan Python dan pasang library
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Mac / Linux
pip install -r requirements.txt

# 3. Jalankan website (model hasil training sudah tersedia di model/best.pt)
python 4_run_website.py
```

Buka **http://127.0.0.1:5000** di browser, tekan **Nyalakan kamera**, lalu dekatkan satu helai daun ke kamera.

Ingin melatih model sendiri dari dataset? Isi API key Roboflow di file `.env`, lalu jalankan `python 1_download_data.py` dan `python 2_train_yolo.py`. Langkah lengkapnya ada di [docs/penggunaan.md](docs/penggunaan.md).

---

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [Instalasi](docs/instalasi.md) | Memasang Python, Git, library, dan menyiapkan API key |
| [Penggunaan](docs/penggunaan.md) | Download dataset, training, tes deteksi, menjalankan website, mode permainan |
| [Data pohon dan foto](docs/data-pohon.md) | Format `pohon.json`, menambah pohon, mengisi foto galeri |
| [SOP pengambilan foto](docs/sop-foto.md) | Aturan foto untuk dataset, foto galeri, dan cara demo |
| [Metodologi](docs/metodologi.md) | Latar belakang, alur sistem, deteksi dan klasifikasi, library, evaluasi |
| [Menjalankan di komputer lain (deploy)](docs/deploy.md) | Cara orang lain menjalankan program, akses dari HP lewat WiFi, masalah umum |
| [Upload ke GitHub](docs/upload-github.md) | Cara mengunggah dan memperbarui proyek ini di GitHub |
| [Website online (Streamlit) dan database](docs/deploy-streamlit.md) | Menjalankan versi Streamlit, menyiapkan database Supabase, dan deploy ke Streamlit Community Cloud |

---

## Struktur folder

```
deteksi-pohon-daun/
├── README.md               ← halaman utama dokumentasi (file ini)
├── requirements.txt        ← daftar library dan versinya
├── pengaturan.py           ← semua pengaturan (epoch, kamera, port, dll)
├── .env.example            ← contoh file API key (salin menjadi .env)
│
├── 1_download_data.py      ← langkah 1: download dataset dari Roboflow
├── 2_train_yolo.py         ← langkah 2: training YOLOv8
├── 3_run_yolo.py           ← langkah 3: tes deteksi lewat jendela kamera
├── 4_run_website.py        ← langkah 4: menjalankan website edukasi
├── streamlit_app.py        ← versi website online (Streamlit), dibantu streamlit_*.py
│
├── data_pohon.py           ← fungsi membaca dan melengkapi data pohon
├── unduh_foto_pohon.py     ← alat bantu mengunduh foto galeri berlisensi terbuka
├── upload_github.py        ← menyiapkan dan mengunggah proyek ke GitHub
│
├── data/pohon.json         ← data edukasi 14 pohon
├── model/best.pt           ← model hasil training
├── templates/index.html    ← halaman website
├── static/                 ← CSS, JavaScript, ikon, dan foto galeri
└── docs/                   ← dokumentasi lengkap dan gambar
```

Folder `dataset/` dan `hasil_training/` muncul setelah langkah 1 dan 2. Keduanya tidak diunggah ke GitHub karena ukurannya besar dan bisa dibuat ulang.

---

## Cara kerja singkat

```
Kamera ─► OpenCV ─► YOLOv8 (deteksi + klasifikasi) ─► kelas + keyakinan
                                                            │
Browser ◄── video berkotak deteksi                          ▼
Browser ◄── permainan dan kartu pohon ◄──── dicocokkan dengan data/pohon.json
```

YOLOv8 menemukan letak daun (kotak/bounding box) sekaligus menentukan jenis pohonnya (kelas dan tingkat keyakinan) dalam satu kali proses. Penjelasan lengkap ada di [docs/metodologi.md](docs/metodologi.md).

---

## Teknologi

| Library | Fungsi |
|---|---|
| [Ultralytics YOLOv8](https://docs.ultralytics.com) (PyTorch) | Training dan deteksi daun |
| [Roboflow](https://roboflow.com) | Pengelolaan dan download dataset berlabel |
| [OpenCV](https://opencv.org) | Membaca kamera dan mengolah gambar |
| [Flask](https://flask.palletsprojects.com) | Server website |
| HTML, CSS, JavaScript | Tampilan website (tanpa framework) |

---

## Hasil training

| Metrik | Nilai |
|---|---|
| Precision | *isi dari hasil training* |
| Recall | *isi dari hasil training* |
| mAP50 | *isi dari hasil training* |
| mAP50-95 | *isi dari hasil training* |

Grafik lengkap (loss, mAP, confusion matrix) dibuat otomatis di `hasil_training/daun_pohon/`. Salin `results.png` dan `confusion_matrix.png` ke `docs/gambar/` jika ingin ditampilkan di sini.

---

## Kredit

- Dataset daun dikelola di Roboflow.
- Foto galeri dari iNaturalist dan Wikimedia Commons dengan lisensi Creative Commons. Daftar pemotret dan lisensinya ada di `static/foto/SUMBER_FOTO.csv`.
- Dibuat oleh Mukhammad Junizar Firmansyah, S1 Teknik Elektro, Universitas Negeri Surabaya.

Kode program menggunakan [lisensi MIT](LICENSE).
