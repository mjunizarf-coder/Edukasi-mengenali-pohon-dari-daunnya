# Pengamatan daun di Lab Merdeka UNESA

[Kembali ke halaman utama](../../README.md)

**Lokasi** · Lab Merdeka, belakang Rektorat Universitas Negeri Surabaya<br>
**Dokumentasi** · Mukhammad Junizar Firmansyah<br>
**Aplikasi** · Streamlit melalui kamera ponsel

Pengunjung memotret daun, lalu aplikasi menampilkan kotak di sekitar bagian gambar yang dideteksi YOLOv8. Tulisan pada kotak memuat prediksi jenis pohon dan nilai keyakinannya. Pilih gambar untuk membuka tangkapan layar ukuran penuh.

| Daun pada tanaman | Daun di atas paving |
| :---: | :---: |
| [<img src="pisang.webp" width="280" alt="Kotak deteksi pisang dengan skor 0,81">](pisang.webp) | [<img src="kelengkeng.webp" width="280" alt="Kotak deteksi kelengkeng dengan skor 0,75">](kelengkeng.webp) |
| **Pisang · 0,81** | **Kelengkeng · 0,75** |
| Daun memenuhi bagian tengah gambar. Daun lain tampak di sekelilingnya. | Bentuk daun yang memanjang terlihat di atas paving. Batas bawah kotak terpotong pada tangkapan layar. |

| Latar dedaunan | Latar batang dan tanah |
| :---: | :---: |
| [<img src="melinjo.webp" width="280" alt="Kotak deteksi melinjo dengan skor 0,94">](melinjo.webp) | [<img src="jati.webp" width="280" alt="Kotak deteksi jati dengan skor 0,87">](jati.webp) |
| **Melinjo · 0,94** | **Jati · 0,87** |
| Kotak menandai daun di bagian depan, sementara beberapa daun lain tampak di belakangnya. | Helai daun lebar dengan tulang daun yang jelas mengisi hampir seluruh gambar hasil deteksi. |

## Membaca hasil

Melinjo memperoleh nilai keyakinan tertinggi pada empat contoh ini. Nilai itu menggambarkan satu prediksi. Untuk membandingkan kinerja antarjenis pohon, diperlukan foto uji dengan identitas pohon yang sudah diverifikasi dan anotasi acuan untuk setiap daun.

Keempat berkas WebP disimpan sebagai dokumentasi lapangan. Gambar sudah memuat antarmuka dan hasil prediksi sehingga dipisahkan dari [dataset pelatihan](../pelatihan.md).
