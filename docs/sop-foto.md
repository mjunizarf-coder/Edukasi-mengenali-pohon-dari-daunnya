# SOP pengambilan foto

[← Kembali ke README](../README.md)

Kualitas model sangat ditentukan oleh kualitas foto dataset. Dokumen ini berisi tiga SOP: foto untuk dataset, foto untuk galeri website, dan cara menggunakan kamera saat demo.

## 1. Foto dataset (untuk training)

### Objek
- Satu helai daun **utuh beserta tangkainya**.
- Untuk **daun majemuk** (angsana, kelengkeng, matoa, tabebuya ungu), foto **seluruh susunan anak daun beserta ibu tangkainya**, karena ciri pembedanya ada pada susunan itu.
- Ambil daun dewasa yang sehat. Daun muda dan daun tua boleh ditambahkan sebagai variasi.

### Kamera dan cahaya
| Aturan | Nilai |
|---|---|
| Jarak kamera ke daun | 20–40 cm |
| Ukuran daun di bingkai | Mengisi sekitar 30–70% bingkai |
| Resolusi | Minimal 640 × 640 piksel, format JPG |
| Fokus | Tajam, tidak buram |
| Cahaya | Cahaya alami yang terang. Hindari bayangan keras dan cahaya dari belakang daun |
| Flash | Jangan dipakai, karena daun mengkilap (sawo, nangka, melati tempel) memantulkan cahaya |

### Variasi (agar model tidak hanya hafal satu kondisi)
- Sisi atas dan sisi bawah daun
- Berbagai sudut: tegak lurus dan sedikit miring
- Berbagai latar: masih di pohon, dipegang tangan, di atas kertas putih atau meja
- Berbagai waktu: pagi dan siang

### Jumlah dan kebersihan data
- Jumlah foto tiap kelas **seimbang**. Sebagai patokan awal, minimal 100 foto per kelas. Kelas yang fotonya jauh lebih banyak membuat model cenderung menebak kelas itu.
- **Hindari foto kembar** (duplikat atau hampir sama persis). Foto kembar yang masuk ke data train sekaligus data test membuat hasil evaluasi terlihat lebih bagus dari kenyataan.
- Buang foto yang buram, gelap, atau daunnya terpotong.

### Pelabelan (di Roboflow)
- Kotak (bounding box) **rapat** mengelilingi seluruh helai daun, termasuk tangkai.
- **Satu kotak per daun.** Semua daun yang terlihat jelas di foto diberi label.
- Nama kelas konsisten: huruf kecil, sama persis dengan daftar kelas, misalnya `bakau hitam`, `tabebuya ungu`.
- Pembagian data, misalnya 70% train, 20% valid, 10% test.

## 2. Foto galeri website

| Aturan | Nilai |
|---|---|
| Orientasi | Mendatar (landscape), rasio 3:2 |
| Resolusi | Lebar minimal 1600 piksel |
| Format | JPG |
| Nama file | `<kunci>_<bagian>.jpg`, contoh `jati_daun.jpg` |
| Lokasi | `static/foto/` |

Isi tiap bagian:
- **Pohon**: pohon utuh terlihat dari batang sampai tajuk, diambil dari jarak agak jauh.
- **Daun**: close-up daun dengan latar polos atau masih di ranting.
- **Bunga**: close-up bunga yang sedang mekar.
- **Buah**: buah atau biji, boleh dibelah agar bagian dalamnya terlihat.

Foto dari internet hanya boleh yang berlisensi terbuka (Creative Commons), dan sumbernya dicatat di `static/foto/SUMBER_FOTO.csv`.

## 3. Saat demo (menggunakan website)

1. Ruangan terang. Hindari membelakangi jendela.
2. Siapkan latar polos di belakang daun, misalnya kertas putih atau dinding.
3. Pegang **satu helai daun**, 20–30 cm dari kamera, sisi atas menghadap kamera.
4. Tahan sekitar **2 detik** sampai permainan atau sorotan muncul.
5. Untuk daun berikutnya, **jauhkan dulu** daun sebelumnya sekitar 3 detik.
6. Jika kamera bermasalah, gunakan **Unggah foto daun**.
7. Sebelum presentasi, uji semua daun yang akan dibawa dan bawa cadangan foto daun di laptop.
