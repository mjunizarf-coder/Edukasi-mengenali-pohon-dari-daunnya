# Menjalankan di komputer lain (deploy)

[← Kembali ke README](../README.md)

Panduan untuk orang lain (dosen, teman, pengelola lab) yang ingin menjalankan program ini dari GitHub.

## Pilihan cara menjalankan

| Cara | Cocok untuk | Butuh training? |
|---|---|---|
| **A. Jalankan website saja** | Demo dan presentasi | Tidak, memakai `model/best.pt` dari GitHub |
| **B. Ulangi dari dataset** | Mempelajari atau mengembangkan model | Ya |
| **C. Buka dari HP lewat WiFi** | Pengunjung lab ikut mencoba | Tidak |

---

## A. Jalankan website saja (paling cepat)

```bash
git clone https://github.com/USERNAME/deteksi-pohon-daun.git
cd deteksi-pohon-daun

python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Mac / Linux

pip install -r requirements.txt
python 4_run_website.py
```

Buka **http://127.0.0.1:5000**. Tidak perlu API key Roboflow dan tidak perlu internet setelah library terpasang.

Detail tiap langkah ada di [Instalasi](instalasi.md).

## B. Ulangi dari dataset

Setelah langkah A:

1. Salin `.env.example` menjadi `.env`, lalu isi `ROBOFLOW_API_KEY` dengan API key Roboflow milik sendiri. Dataset di Roboflow harus bisa diakses oleh akun tersebut. Jika dataset bersifat privat, minta pemilik dataset untuk membagikannya, atau ganti `ROBOFLOW_WORKSPACE`, `ROBOFLOW_PROJECT`, dan `ROBOFLOW_VERSION` di `pengaturan.py`.
2. Jalankan berurutan:
   ```bash
   python 1_download_data.py
   python 2_train_yolo.py
   python 4_run_website.py
   ```

Penjelasan tiap langkah ada di [Penggunaan](penggunaan.md).

## C. Buka dari HP lewat WiFi yang sama

Website tetap berjalan di laptop, tetapi bisa dibuka dari HP atau laptop lain yang tersambung ke WiFi yang sama.

1. Ubah di `pengaturan.py`:
   ```python
   HOST = "0.0.0.0"
   ```
2. Jalankan `python 4_run_website.py`.
3. Cari alamat IP laptop:
   - Windows: `ipconfig`, lihat **IPv4 Address** (misalnya `192.168.1.10`)
   - Mac/Linux: `ip addr` atau `ifconfig`
4. Di HP, buka `http://192.168.1.10:5000`.
5. Jika Windows menampilkan peringatan firewall, pilih **Allow access** untuk jaringan Private.

Catatan:
- Video yang tampil adalah **kamera laptop**, bukan kamera HP. Untuk memakai daun dari HP, gunakan tombol **Unggah foto daun**, yang di HP bisa langsung membuka kamera.
- Beberapa WiFi kampus memisahkan perangkat (client isolation) sehingga HP tidak bisa membuka alamat laptop. Gunakan hotspot HP atau router sendiri.

---

## Menjalankan sebagai pameran di lab

Untuk laptop atau mini PC yang dipasang di lab:
- Buat file `jalankan.bat` di folder proyek berisi:
  ```bat
  cd /d "%~dp0"
  call venv\Scripts\activate.bat
  python 4_run_website.py
  ```
  Letakkan shortcut file ini di folder Startup Windows (`Win + R`, ketik `shell:startup`) agar website menyala otomatis saat komputer dinyalakan.
- Buka browser dalam mode layar penuh (`F11`) di alamat `http://127.0.0.1:5000`.
- Pilih mode **Main tebak-tebakan dulu** agar pengunjung ikut menjawab.

---

## Masalah umum

**`ModuleNotFoundError` saat menjalankan skrip**
Virtual environment belum aktif. Jalankan `venv\Scripts\activate` (Windows) atau `source venv/bin/activate` (Mac/Linux), lalu ulangi.

**Model belum ada / `model/best.pt` tidak ditemukan**
Pastikan file `model/best.pt` ikut terunduh dari GitHub, atau jalankan training (cara B).

**Kamera tidak menyala / layar hitam**
Tutup aplikasi lain yang memakai kamera (Zoom, Meet, aplikasi Kamera). Untuk kamera USB, ubah `KAMERA = 1` di `pengaturan.py`. Di Mac, izinkan Terminal mengakses kamera di **System Settings › Privacy & Security › Camera**.

**`3_run_yolo.py` error "The function is not implemented"**
Library roboflow ikut memasang `opencv-python-headless` yang tidak bisa membuka jendela. Perbaiki dengan:
```bash
pip uninstall -y opencv-python-headless opencv-python
pip install opencv-python
```
Website (`4_run_website.py`) tidak terpengaruh masalah ini.

**Port 5000 sudah dipakai** (sering terjadi di Mac karena AirPlay)
Ubah `PORT = 5001` di `pengaturan.py`, lalu buka `http://127.0.0.1:5001`.

**Training error "out of memory" atau sangat lambat**
Kecilkan `BATCH` menjadi 8 atau 4 di `pengaturan.py`, atau training di Google Colab.

**Daun sulit terdeteksi**
Gunakan latar polos, cahaya terang, dan satu helai daun saja (lihat [SOP](sop-foto.md#3-saat-demo-menggunakan-website)). Bisa juga turunkan `CONFIDENCE` menjadi 0.3.

**Daun terdeteksi, tetapi kartu bertuliskan data belum diisi**
Kunci di `data/pohon.json` belum sama dengan nama kelas dataset. Lihat [Data pohon](data-pohon.md#aturan-pengisian).

**Website tidak terbuka setelah mengedit `pohon.json`**
Kemungkinan ada kesalahan penulisan JSON (lupa koma atau tanda kutip). Periksa dengan https://jsonlint.com.
