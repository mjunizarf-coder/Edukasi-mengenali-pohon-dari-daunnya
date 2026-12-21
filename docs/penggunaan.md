# Penggunaan

[← Kembali ke README](../README.md)

Program terdiri dari 4 langkah berurutan. Jalankan semua perintah dari folder proyek dengan virtual environment aktif (lihat [Instalasi](instalasi.md)).

```
1_download_data.py  →  2_train_yolo.py  →  3_run_yolo.py (opsional)  →  4_run_website.py
   dataset              model/best.pt          tes deteksi                  website
```

Jika `model/best.pt` sudah ada, langsung ke **Langkah 4**.

---

## Langkah 1. Download dataset

```bash
python 1_download_data.py
```

Yang dilakukan:
1. Mengunduh dataset daun format YOLOv8 dari Roboflow ke folder `dataset/`
2. Merapikan path di `dataset/data.yaml` agar langsung bisa dipakai training
3. Menampilkan jumlah foto train/valid/test dan daftar kelas
4. Menambahkan isian kosong di `data/pohon.json` untuk kelas yang belum punya data edukasi

Butuh API key di file `.env`. Jika folder `dataset/` sudah ada, download dilewati. Hapus folder itu jika ingin mengunduh ulang.

## Langkah 2. Training YOLOv8

```bash
python 2_train_yolo.py
```

- Model awal `yolov8n.pt` (sudah dilatih dengan dataset COCO) dilatih ulang dengan foto daun. Teknik ini disebut *transfer learning*.
- Model terbaik otomatis disalin ke `model/best.pt`.
- Grafik hasil (loss, precision, recall, mAP, confusion matrix) ada di `hasil_training/daun_pohon/`.

Perkiraan waktu: beberapa menit dengan GPU, sekitar 1 jam atau lebih dengan CPU. Untuk percobaan cepat, kecilkan `EPOCHS` di `pengaturan.py`, misalnya menjadi 10.

> **Tidak punya GPU?** Training bisa dilakukan di Google Colab (GPU gratis). Unggah folder proyek, jalankan langkah 1 dan 2 di Colab, lalu unduh `model/best.pt` dan simpan di folder `model/` di laptop.

## Langkah 3. Tes deteksi (opsional)

```bash
python 3_run_yolo.py              # pakai webcam
python 3_run_yolo.py daun.jpg     # pakai foto
```

Membuka jendela berisi gambar berkotak deteksi. Tekan `q` untuk menutup. Langkah ini berguna untuk memastikan model bekerja sebelum menjalankan website.

## Langkah 4. Jalankan website

```bash
python 4_run_website.py
```

Buka **http://127.0.0.1:5000** di browser. Untuk menghentikan website, tekan `Ctrl + C` di terminal.

### Menggunakan website

1. Tekan **Nyalakan kamera**.
2. Dekatkan **satu helai daun** ke kamera (jarak 20–30 cm, latar polos), tahan sekitar 2 detik.
3. Untuk daun berikutnya, jauhkan dulu daun sebelumnya dari kamera sekitar 3 detik.
4. Jika kamera bermasalah, pakai tombol **Unggah foto daun**.

### Pilihan "Saat daun dikenali"

| Pilihan | Yang terjadi |
|---|---|
| **Main tebak-tebakan dulu** (bawaan) | Nama pohon dirahasiakan, kotak di video juga tanpa nama. Pengguna menjawab 3 soal, lalu kartu pohon dibuka |
| **Langsung tampilkan pohonnya** | Jendela sorotan berisi foto dan ringkasan pohon langsung muncul |
| **Isi kartu saja** | Hanya kartu pohon di samping kamera yang berganti |

### Permainan "tebak pohon misteri"

1. **Soal 1, amati daunnya**: daun tunggal, majemuk menyirip, atau majemuk menjari?
2. **Soal 2, amati bentuknya**: bentuk helai (atau anak daun) paling mirip yang mana?
3. **Soal 3, tebak pohonnya**: pilih nama pohon berdasarkan petunjuk ciri-cirinya.
4. Kartu pohon terbuka dengan cap **Ditemukan**, lalu tersedia **2 soal bonus**.

Setiap jawaban benar memberi 1 bintang (maksimal 5). Skor terbaik tiap pohon tersimpan di browser dan tampil di bagian **Koleksi pohon**. Tombol **Lewati** tersedia jika waktu presentasi terbatas.

### Bagian halaman website

| Bagian | Isi |
|---|---|
| Kamera | Video dengan kotak deteksi, tombol kamera dan unggah foto |
| Kartu pohon | Galeri foto, nama, deskripsi, tab **Daun**, **Pohon**, **Bunga dan biji**, **Klasifikasi**, **Manfaat** |
| Koleksi pohon | Ke-14 pohon beserta bintang dari permainan, bisa disaring daun tunggal atau majemuk |
| Kenali istilah daun | Kamus bergambar jenis, bentuk, dan tepi daun |
| Bagaimana komputer mengenali daun? | Alur kerja sistem |

---

## Pengaturan

Semua pengaturan ada di `pengaturan.py`:

| Pengaturan | Fungsi | Nilai awal |
|---|---|---|
| `MODEL_AWAL` | Ukuran YOLOv8: `yolov8n.pt` (ringan), `yolov8s.pt`, `yolov8m.pt` (lebih akurat, lebih lambat) | `yolov8n.pt` |
| `EPOCHS` | Jumlah putaran training | 50 |
| `UKURAN_GAMBAR` | Ukuran gambar saat training (piksel) | 640 |
| `BATCH` | Gambar per langkah training. Kecilkan jika memori kurang | 16 |
| `DEVICE` | `None` otomatis, `"cpu"`, atau `0` untuk GPU pertama | `None` |
| `PATIENCE` | Training berhenti jika sekian epoch tidak ada peningkatan | 20 |
| `CONFIDENCE` | Batas keyakinan minimal agar daun dianggap terdeteksi | 0.5 |
| `KAMERA` | Nomor kamera: 0 = webcam laptop, 1 = kamera USB | 0 |
| `HOST`, `PORT` | Alamat website. `HOST = "0.0.0.0"` agar bisa dibuka dari HP | `127.0.0.1`, 5000 |
| `NAMA_LOKASI` | Nama lokasi yang tampil di website | Lab Merdeka UNESA |
| `SOROTAN_TUTUP_OTOMATIS` | Detik sampai jendela sorotan menutup sendiri, `0` = tidak | 15 |

API key Roboflow tidak ditulis di `pengaturan.py`, melainkan di file `.env`.
