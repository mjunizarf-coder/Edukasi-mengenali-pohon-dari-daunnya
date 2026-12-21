# Metodologi

[← Kembali ke README](../README.md)

## 1. Latar belakang

Lab Merdeka UNESA memiliki beragam jenis pohon, dari pohon buah seperti nangka dan matoa sampai pohon peneduh seperti angsana dan tabebuya. Namun, sebagian besar pengunjung, termasuk mahasiswa, belum dapat mengenali pohon-pohon tersebut. Papan nama tidak selalu tersedia, dan informasinya umumnya hanya berupa nama.

Daun dipilih sebagai dasar pengenalan karena tersedia hampir sepanjang tahun, sedangkan bunga dan buah hanya muncul pada musim tertentu. Ciri daun seperti jenis, bentuk, dan tepinya juga sudah lama digunakan dalam botani untuk mengidentifikasi tumbuhan. Proyek ini menggabungkan pengetahuan tersebut dengan *computer vision* agar pengenalan dapat dilakukan secara real-time melalui kamera.

## 2. Tujuan

1. Membangun model YOLOv8 untuk mendeteksi dan mengklasifikasi 14 jenis pohon berdasarkan daunnya.
2. Menyajikan hasil pengenalan dalam website edukasi yang interaktif.
3. Meningkatkan keterlibatan pengguna melalui permainan tebak pohon sebelum informasi pohon ditampilkan.

## 3. Alur sistem

```
Kamera ─► OpenCV membaca frame ─► YOLOv8 ─► kotak + kelas + keyakinan
                                                   │
                                                   ▼
Browser ◄── permainan dan kartu pohon ◄── dicocokkan dengan data/pohon.json
```

Semua proses berjalan di laptop, sehingga tidak memerlukan internet saat digunakan.

## 4. Dataset

| Aspek | Keterangan |
|---|---|
| Sumber | Roboflow, format YOLOv8 |
| Jumlah kelas | 14: angsana, bakau hitam, glodokan, jati, kelengkeng, kupu kupu, matoa, melati tempel, melinjo, nangka, pisang, sawo, sirsak, tabebuya ungu |
| Label | Bounding box mengelilingi setiap daun |
| Pembagian | Train, valid, test (jumlah ditampilkan oleh `1_download_data.py`) |

Aturan pengambilan foto ada di [SOP pengambilan foto](sop-foto.md).

## 5. Training

| Parameter | Nilai | Alasan |
|---|---|---|
| Model awal | `yolov8n.pt` (pretrained COCO) | Transfer learning: lebih cepat dan tetap akurat dengan data terbatas. Versi nano paling ringan sehingga bisa real-time di laptop |
| Epoch | 50 | Jumlah putaran mempelajari seluruh dataset |
| Ukuran gambar | 640 piksel | Ukuran standar YOLOv8 |
| Batch | 16 | Jumlah gambar per langkah |
| Early stopping | 20 epoch | Training berhenti jika tidak ada peningkatan, mencegah overfitting |
| Output | `model/best.pt` | Bobot dengan hasil validasi terbaik |

## 6. Deteksi dan klasifikasi

Sistem melakukan dua pekerjaan sekaligus:

| Pekerjaan | Pertanyaan | Keluaran |
|---|---|---|
| **Deteksi** | Di mana daunnya? | Bounding box (koordinat kotak) |
| **Klasifikasi** | Daun pohon apa? | Nama kelas dan nilai keyakinan (confidence) |

YOLOv8 adalah detektor **satu tahap (one-stage)** dan **anchor-free**, sehingga keduanya dihasilkan dalam satu kali proses:

1. **Backbone** mengekstrak ciri gambar seperti tepi daun, pola tulang daun, dan bentuk helai.
2. **Neck** menggabungkan ciri dari berbagai ukuran (multi-skala), sehingga daun besar maupun kecil tetap terdeteksi.
3. **Head** (decoupled) mengeluarkan dua hasil terpisah: koordinat kotak dan peluang untuk setiap kelas.

Aturan pengambilan keputusan di sistem ini:
- Hasil dengan keyakinan di bawah **0,5** diabaikan (`CONFIDENCE` di `pengaturan.py`).
- Jika ada beberapa daun dalam satu frame, dipakai yang **keyakinannya tertinggi**.
- Hasil dianggap **stabil** jika kelas yang sama muncul **2 kali berturut-turut** (sekitar 1,4 detik). Ini mencegah tampilan berganti-ganti karena satu frame yang salah.
- Nama kelas dicocokkan dengan kunci di `data/pohon.json` untuk menampilkan data edukasi.

## 7. Website

| Bagian | Teknologi | Fungsi |
|---|---|---|
| Server | Flask | Menjalankan model dan menyediakan halaman |
| `/video` | MJPEG stream | Siaran kamera berkotak deteksi |
| `/deteksi` | JSON, diambil browser setiap 0,7 detik | Hasil deteksi terbaru |
| `/unggah` | POST foto | Deteksi dari foto (cadangan jika kamera bermasalah) |
| Tampilan | HTML, CSS, JavaScript | Permainan, kartu pohon, koleksi, kamus istilah |

Pada mode permainan, server menggambar kotak deteksi **tanpa nama pohon** agar jawaban tidak bocor sebelum pengguna menjawab.

## 8. Library

| Library | Versi | Fungsi |
|---|---|---|
| Ultralytics | ≥ 8.3.0 | YOLOv8: training dan deteksi |
| PyTorch | ikut Ultralytics | Mesin deep learning di balik YOLOv8 |
| Roboflow | ≥ 1.1.0 | Download dataset berlabel |
| OpenCV | ≥ 4.8.0 | Membaca kamera, mengolah dan mengubah gambar ke JPG |
| Flask | ≥ 3.0.0 | Server website |
| NumPy, PyYAML | ikut Ultralytics | Data gambar dan file `data.yaml` |

## 9. Evaluasi

| Metrik | Arti |
|---|---|
| Precision | Dari semua tebakan model, berapa persen yang benar |
| Recall | Dari semua daun yang ada, berapa persen yang berhasil ditemukan |
| mAP50 | Rata-rata ketepatan kotak dan kelas dengan batas tumpang tindih (IoU) 50% |
| mAP50-95 | Rata-rata ketepatan pada batas IoU 50% sampai 95% (lebih ketat) |
| Confusion matrix | Kelas mana yang sering tertukar |

Semua grafik dibuat otomatis di `hasil_training/daun_pohon/` setelah training.

## 10. Keterbatasan dan pengembangan

- Model hanya mengenali 14 kelas yang ada di dataset. Daun dari pohon lain bisa dikira salah satu dari 14 kelas tersebut.
- Akurasi menurun pada cahaya gelap, daun rusak, atau beberapa daun yang bertumpuk.
- Pengembangan selanjutnya: menambah kelas dan data, serta membuat versi online atau aplikasi HP agar kamera pengunjung dapat langsung digunakan.
