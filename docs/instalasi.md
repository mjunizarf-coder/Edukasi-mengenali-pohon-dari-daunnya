# Instalasi

[← Kembali ke README](../README.md)

Panduan ini untuk memasang program dari nol di laptop atau PC.

## 1. Kebutuhan

| Kebutuhan | Keterangan |
|---|---|
| Sistem operasi | Windows 10/11, macOS, atau Linux |
| Python | 3.10 atau 3.11 (minimal 3.9) |
| Git | Untuk mengambil kode dari GitHub |
| Webcam | Bawaan laptop atau kamera USB |
| RAM | Minimal 4 GB, disarankan 8 GB |
| GPU NVIDIA | Tidak wajib. Hanya mempercepat training |
| Ruang disk | Sekitar 3 GB (library PyTorch cukup besar) |

## 2. Pasang Python

1. Unduh Python 3.11 dari https://www.python.org/downloads/
2. Saat memasang di Windows, **centang "Add python.exe to PATH"**.
3. Periksa di terminal (Command Prompt / PowerShell / Terminal):
   ```bash
   python --version
   ```
   Hasilnya harus `Python 3.10.x` atau `Python 3.11.x`. Di Mac/Linux, perintahnya mungkin `python3`.

## 3. Pasang Git

1. Unduh dari https://git-scm.com/downloads lalu pasang dengan pilihan bawaan.
2. Periksa:
   ```bash
   git --version
   ```

## 4. Ambil kode program

```bash
git clone https://github.com/USERNAME/deteksi-pohon-daun.git
cd deteksi-pohon-daun
```

Ganti `USERNAME` dengan nama akun GitHub pemilik repository. Tanpa Git, kode juga bisa diunduh dari halaman GitHub lewat tombol **Code › Download ZIP**, lalu diekstrak.

## 5. Buat lingkungan Python (virtual environment)

Lingkungan terpisah membuat library proyek ini tidak bercampur dengan proyek lain.

```bash
python -m venv venv
```

Aktifkan setiap kali membuka terminal baru:

```bash
venv\Scripts\activate          # Windows (Command Prompt / PowerShell)
source venv/bin/activate       # Mac / Linux
```

Jika berhasil, muncul tulisan `(venv)` di awal baris terminal.

> Windows PowerShell menolak `activate` karena "running scripts is disabled"? Jalankan sekali:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## 6. Pasang library

```bash
pip install -r requirements.txt
```

Isi `requirements.txt`:

| Library | Versi | Fungsi |
|---|---|---|
| ultralytics | ≥ 8.3.0 | YOLOv8 (sudah termasuk PyTorch, NumPy, PyYAML) |
| roboflow | ≥ 1.1.0 | Download dataset |
| flask | ≥ 3.0.0 | Website |
| opencv-python | ≥ 4.8.0 | Kamera dan gambar |

Proses ini butuh beberapa menit karena PyTorch berukuran besar.

**Punya GPU NVIDIA dan ingin training lebih cepat?** Pasang PyTorch versi CUDA sesuai petunjuk di https://pytorch.org/get-started/locally/ sebelum menjalankan perintah di atas.

## 7. Siapkan API key Roboflow (hanya untuk download dataset)

Langkah ini **hanya diperlukan jika ingin mengunduh dataset dan training ulang**. Untuk sekadar menjalankan website dengan `model/best.pt` yang sudah ada, lewati langkah ini.

1. Salin file `.env.example` menjadi `.env`:
   ```bash
   copy .env.example .env         # Windows
   cp .env.example .env           # Mac / Linux
   ```
2. Buka `.env`, lalu isi API key:
   ```
   ROBOFLOW_API_KEY=api_key_kamu
   ```
   API key ada di Roboflow: **Settings › API Keys**.

File `.env` sudah terdaftar di `.gitignore`, jadi tidak akan ikut terunggah ke GitHub.

## 8. Periksa instalasi

```bash
python -c "import ultralytics, flask, cv2; print('Siap:', ultralytics.__version__)"
```

Jika muncul `Siap: 8.x.x`, instalasi berhasil. Lanjut ke [Penggunaan](penggunaan.md).
