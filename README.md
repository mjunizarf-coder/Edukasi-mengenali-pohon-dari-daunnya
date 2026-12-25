# Kenali Pohon dari Daunnya

**Lab Merdeka · Universitas Negeri Surabaya**

Arahkan kamera ke sehelai daun untuk mengenal pohon di sekitar Lab Merdeka, belakang Rektorat UNESA. Aplikasi menggunakan YOLOv8 untuk mendeteksi daun dan menghubungkannya dengan koleksi 14 jenis pohon. Pengunjung bisa membaca kartu pohon atau menebak jenisnya lewat kuis.

[Mulai di laptop](#jalankan-di-laptop) · [Catatan lapangan](docs/lab-merdeka/README.md) · [Dataset dan pelatihan](docs/pelatihan.md) · [Panduan Streamlit](docs/github.md)

## Uji lapangan di Lab Merdeka UNESA

Empat tangkapan layar berikut memperlihatkan hasil deteksi dari kamera ponsel saat menggunakan aplikasi Streamlit. Klik gambar untuk melihat tampilan aslinya.

| Pisang | Kelengkeng | Melinjo | Jati |
| :---: | :---: | :---: | :---: |
| [![Prediksi pisang pada daun yang masih menempel di tanaman](docs/lab-merdeka/pisang.webp)](docs/lab-merdeka/pisang.webp) | [![Prediksi kelengkeng dengan latar paving](docs/lab-merdeka/kelengkeng.webp)](docs/lab-merdeka/kelengkeng.webp) | [![Prediksi melinjo dengan latar dedaunan](docs/lab-merdeka/melinjo.webp)](docs/lab-merdeka/melinjo.webp) | [![Prediksi jati dengan latar batang dan tanah](docs/lab-merdeka/jati.webp)](docs/lab-merdeka/jati.webp) |
| **0,81** | **0,75** | **0,94** | **0,87** |

Angka di bawah gambar menunjukkan keyakinan model pada kotak deteksi yang terlihat. Akurasi keseluruhan perlu diukur secara terpisah dengan data berlabel.

*Dokumentasi lapangan oleh Mukhammad Junizar Firmansyah, Lab Merdeka UNESA.*


## Jalankan di laptop

**Model sudah tersedia di `model/best.pt`.** Aplikasi bisa dicoba tanpa mengunduh dataset, membuat akun Roboflow, atau melatih ulang model.

Gunakan Python 3.12 64-bit. Ekstrak ZIP atau klona repositori, lalu buka terminal di folder yang memuat `pengaturan.py`. Instalasi pertama memerlukan internet. Perintah ini memakai PyTorch CPU agar bisa digunakan tanpa GPU NVIDIA.

### Windows · PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe 4_run_website.py
```

### Linux · x86-64

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cpu
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python 4_run_website.py
```

Di macOS dengan Apple Silicon, gunakan blok Linux dan lewati baris `--index-url` agar pip memilih paket bawaan untuk macOS.

Buka **[http://127.0.0.1:5000](http://127.0.0.1:5000)**. Klik **Unggah foto daun** untuk mencoba tanpa webcam. Untuk kamera langsung, klik **Nyalakan kamera**. Hentikan server dengan Ctrl+C. Saat membuka kembali proyek, cukup jalankan baris terakhir.

<details>
<summary>Lihat tampilan Flask di laptop</summary>

![Halaman utama Flask untuk kamera dan unggahan](docs/tampilan.png)

</details>

## Pilihan antarmuka

Perintah berikut memakai `python` dari lingkungan proyek. Di Windows ganti `python` dengan `.\.venv\Scripts\python.exe`, di Linux atau macOS gunakan `.venv/bin/python`.

| Kebutuhan | Perintah | Sumber gambar |
| --- | --- | --- |
| Demo kelas dengan video langsung | `python 4_run_website.py` | Webcam komputer yang menjalankan Flask atau unggahan |
| Permainan, koleksi, papan skor dan statistik | `python -m streamlit run streamlit_app.py` | Kamera perangkat pengunjung atau unggahan |
| Cek deteksi lewat jendela OpenCV | `python 3_run_yolo.py` | Webcam, tekan **q** untuk keluar |
| Cek satu gambar | `python 3_run_yolo.py "foto daun.jpg"` | Foto di komputer, tekan tombol apa pun untuk keluar |

Gunakan satu aplikasi kamera pada satu waktu. Untuk melihat hasil terbaik, ambil satu daun utuh dengan pencahayaan merata dan latar polos. Mode tebak menyembunyikan nama pada gambar sampai kartu dibuka.

## Peta proyek

| Lokasi | Fungsi |
| --- | --- |
| [pengaturan.py](pengaturan.py) | Kamera, ambang deteksi, lokasi, port, dataset dan parameter pelatihan |
| [daun/inferensi.py](daun/inferensi.py) | Memuat YOLO dan memilih deteksi dengan keyakinan tertinggi |
| [daun/kamera.py](daun/kamera.py), [daun/cli.py](daun/cli.py) | Akses kamera dan tampilan OpenCV |
| [daun/web.py](daun/web.py), [templates](templates), [static](static) | Server Flask, halaman, permainan, ikon dan foto |
| [daun/streamlit_ui](daun/streamlit_ui) | Halaman Streamlit, kartu, kuis dan database |
| [daun/katalog.py](daun/katalog.py), [data/pohon.json](data/pohon.json) | Pencocokan nama kelas ke data edukasi |
| [daun/dataset.py](daun/dataset.py), [daun/latih.py](daun/latih.py) | Penyiapan data dan pelatihan opsional |
| [tests](tests) | Tes model, unggahan, kamera simulasi, galeri, permainan dan penanganan data |

## Model dan data

Versi ini mempertahankan YOLOv8n deteksi dengan ambang keyakinan **0,50**. Semua kotak yang lolos ambang tetap digambar. Kartu pohon menggunakan prediksi dengan keyakinan tertinggi. Angka tersebut menyatakan keyakinan model untuk suatu deteksi.

Model lama menyimpan 15 ID kelas. ID 0 bernama `0` dan tidak memiliki kartu edukasi. ID 1–14 sesuai dengan 14 jenis pohon. Urutan kelas dipertahankan agar bobot dan label tetap cocok. Lihat [dataset lama dan pelatihan](docs/pelatihan.md).

## Pengujian dan bantuan

```bash
python -m pip check
python -m unittest discover -s tests -v
```

- Jika kamera tidak terbuka, periksa izin perangkat, tutup aplikasi lain yang memakai webcam dan coba `KAMERA = 1` di pengaturan.
- Jika muncul `ModuleNotFoundError`, pastikan pemasangan dan eksekusi memakai Python dari lingkungan yang sama.
- Untuk galat `libGL.so.1` di Debian atau Ubuntu, pasang paket sistem yang tercantum di [packages.txt](packages.txt). Jendela OpenCV perlu sesi desktop.
- Jika model tidak ditemukan, periksa apakah `model/best.pt` ikut diekstrak. Jalankan hanya bobot dari sumber tepercaya.
- Untuk mengubah lokasi dan port, edit `HOST` dan `PORT`. Pertahankan alamat lokal bawaan untuk demo di satu laptop.

## Panduan

- [Menyiapkan GitHub dan Streamlit](docs/github.md)
- [Menggunakan dataset lama atau melatih ulang](docs/pelatihan.md)
- [Mengedit kartu dan foto](docs/data-pohon.md)
- [Panduan pengambilan foto](docs/sop-foto.md)

## Kredit

Dikembangkan oleh Mukhammad Junizar Firmansyah untuk Lab Merdeka UNESA. Lihat [lisensi kode proyek](LICENSE), [atribusi foto per berkas](static/foto/SUMBER_FOTO.csv), [sumber dataset](https://universe.roboflow.com/celines-workspace-nrffi/dataset-ai-qgdbj/dataset/1) dan [Ultralytics](https://github.com/ultralytics/ultralytics). Periksa ketentuan masing-masing komponen sebelum mendistribusikan ulang. Sejumlah foto memakai lisensi CC BY-NC.
