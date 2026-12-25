# Dataset lama dan pelatihan opsional

[Kembali ke panduan utama](../README.md)

Untuk menjalankan aplikasi dengan model lama, langsung jalankan `4_run_website.py`. Langkah di bawah berguna jika kamu ingin memeriksa data atau melatih ulang. Gunakan Python dari lingkungan proyek.

## Memasang data lama

1. Buka folder proyek yang berisi `pengaturan.py`.
2. Ekstrak isi **Dataset_Lama_UNESA.zip** ke folder tersebut. Pastikan ada `dataset/data.yaml` dan `yolov8n.pt` tepat di samping folder `model/`. Jika sudah punya data lokal, simpan terpisah agar tidak tertimpa.
3. Jalankan `python 1_download_data.py`. Program mendahulukan data lokal. Dengan paket ini kamu tidak perlu mengisi API key atau memasang SDK Roboflow.

| Bagian | Gambar | File label | Lokasi gambar |
| --- | ---: | ---: | --- |
| Latih | 435 | 435 | `dataset/train/images` |
| Validasi | 41 | 41 | `dataset/valid/images` |
| Uji | 21 | 21 | `dataset/test/images` |
| **Total** | **497** | **497** | |

Sumber data lama adalah [DATASET AI versi 1](https://universe.roboflow.com/celines-workspace-nrffi/dataset-ai-qgdbj/dataset/1). Ekspor menyebut lisensi CC BY 4.0. Foto dan label dipertahankan. Entri lokasi absolut lama telah dihapus dari salinan `data.yaml`. Skrip 1 dan 2 membuat ulang `dataset/data_lokal.yaml` untuk komputer saat ini. Folder validasi harus berisi gambar agar hasil validasi terpisah dari data latih.

### Urutan label dan arti hasil

ID 0 tetap bernama `0`. Tidak ada kartu untuk ID tersebut. ID 1–14 berturut-turut adalah angsana, bakau hitam, glodokan, jati, kelengkeng, kupu kupu, matoa, melati tempel, melinjo, nangka, pisang, sawo, sirsak dan tabebuya ungu. Jangan menggeser ID tanpa menyesuaikan label dan melatih ulang model.

Label lama memuat koordinat poligon. Mode deteksi YOLO memakai kotak pembatas dari anotasi tersebut. Aplikasi ini tetap menghasilkan kotak dan nama kelas. Belum ada data baru atau bobot segmentasi dalam paket.

## Melatih ulang

**Jalankan hanya jika ingin mengganti model aktif.** Perintah ini memakai `yolov8n.pt` sebagai bobot awal, kemudian memasang bobot terbaik ke `model/best.pt`. Salinan model sebelumnya disimpan di `hasil_training/cadangan/`. Simpan salinan hasil eksperimen lama sebelum mengulang pelatihan karena nama folder hasil digunakan kembali.

```bash
python 2_train_yolo.py
```

Parameter bawaan di [pengaturan.py](../pengaturan.py) mempertahankan 100 epoch maksimum, ukuran 640, batch 16, patience 20, dan pemilihan perangkat otomatis. Instalasi CPU di README akan memakai CPU. Restart aplikasi setelah mengganti model. Untuk mengembalikan model lama, salin cadangan yang diinginkan ke `model/best.pt`.

### Acuan eksperimen lama

Log asli berakhir pada epoch 47. Baris epoch 27 mencatat hasil validasi berikut.

| Precision | Recall | mAP50 | mAP50–95 |
| ---: | ---: | ---: | ---: |
| 88,21% | 69,77% | 80,96% | 75,43% |

Angka tersebut berasal dari log pelatihan lama. Hasil pelatihan ulang bisa berbeda. Metrik mAP merangkum kualitas deteksi pada data validasi dan tidak menunjukkan persentase foto yang pasti akan dikenali saat demo.

## Opsi unduh dari Roboflow

Bila tidak memakai ZIP data, buat lingkungan terpisah untuk SDK agar varian OpenCV yang dipasang SDK tidak mengganggu jendela webcam. Salin `.env.example` menjadi `.env`, isi `ROBOFLOW_API_KEY` milikmu dan pastikan akun memiliki akses ke proyek yang diatur di `pengaturan.py`.

Windows PowerShell

```powershell
py -3.12 -m venv .venv-data
.\.venv-data\Scripts\python.exe -m pip install -r requirements/roboflow.txt
.\.venv-data\Scripts\python.exe 1_download_data.py
```

Linux atau macOS

```bash
python3.12 -m venv .venv-data
.venv-data/bin/python -m pip install -r requirements/roboflow.txt
.venv-data/bin/python 1_download_data.py
```

Setelah selesai, kembali ke Python dari `.venv` untuk aplikasi dan pelatihan. Jika `yolov8n.pt` tidak tersedia secara lokal, pelatihan dapat memerlukan internet untuk mengambil bobot awal.

## Pemeriksaan setelah penataan kode

Versi awal dan versi terstruktur diuji pada CPU dengan Python 3.12 di Linux. Kedua versi menjalankan model yang sama melalui endpoint unggah Flask. Setiap foto dikirim dua kali, dengan dan tanpa nama kelas pada gambar.

| Sumber | Foto | Perbandingan | Hasil identik |
| --- | ---: | ---: | ---: |
| Validasi | 41 | 82 | 82 |
| Uji | 21 | 42 | 42 |

Pemeriksaan mencakup status deteksi, kelas, kunci katalog, keyakinan yang dikirim Flask dan isi JPEG hasil deteksi. Hasil identik menunjukkan bahwa perubahan kode mempertahankan keluaran versi sebelumnya. Kesalahan prediksi yang sudah ada juga dapat tetap muncul.

SHA-256 berkas `model/best.pt` lama adalah `d779e73c1e4fd34928b573c9cf23c3a747ca8935ce8112bbffb86d78c8aeaa29`.
