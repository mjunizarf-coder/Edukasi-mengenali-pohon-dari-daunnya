"""
PENGATURAN PROYEK
=================
Semua angka dan nama file yang bisa diubah ada di sini.
File lain cukup memanggil:  import pengaturan as cfg
"""
import os
from pathlib import Path

# Folder utama proyek (otomatis, tidak perlu diubah)
FOLDER_PROYEK = Path(__file__).resolve().parent

def baca_rahasia(nama):
    """Baca nilai rahasia dari environment variable atau file .env.
    File .env tidak ikut diunggah ke GitHub (lihat .gitignore), jadi API key tetap aman."""
    if os.environ.get(nama):
        return os.environ[nama]
    file_env = FOLDER_PROYEK / ".env"
    if file_env.exists():
        for baris in file_env.read_text(encoding="utf-8").splitlines():
            kunci, _, nilai = baris.partition("=")
            if kunci.strip() == nama:
                return nilai.strip().strip('"').strip("'")
    return ""



# ---------------------------------------------------------------
# 1. ROBOFLOW (sumber dataset)
# ---------------------------------------------------------------
# API key ditulis di file .env (salin dari .env.example), bukan di sini
ROBOFLOW_API_KEY = baca_rahasia("ROBOFLOW_API_KEY")
ROBOFLOW_WORKSPACE = "celines-workspace-nrffi"
ROBOFLOW_PROJECT = "dataset-ai-qgdbj"
ROBOFLOW_VERSION = 1

# Tempat dataset disimpan setelah di-download
FOLDER_DATASET = FOLDER_PROYEK / "dataset"


# ---------------------------------------------------------------
# 2. TRAINING YOLOv8
# ---------------------------------------------------------------
MODEL_AWAL = "yolov8n.pt"   # n = nano (paling ringan). Pilihan lain: yolov8s.pt, yolov8m.pt
EPOCHS = 100                 # berapa kali model mempelajari seluruh dataset
UKURAN_GAMBAR = 640         # ukuran gambar saat training (piksel)
BATCH = 16                  # kecilkan (8 atau 4) jika memori/RAM tidak cukup
DEVICE = None               # None = otomatis (GPU jika ada), "cpu" = paksa CPU, 0 = GPU pertama
PATIENCE = 20               # berhenti lebih awal jika 20 epoch tidak ada peningkatan

FOLDER_HASIL_TRAINING = FOLDER_PROYEK / "hasil_training"
NAMA_TRAINING = "daun_pohon"


# ---------------------------------------------------------------
# 3. DETEKSI (dipakai oleh 3_run_yolo.py dan 4_run_website.py)
# ---------------------------------------------------------------
MODEL_DETEKSI = FOLDER_PROYEK / "model" / "best.pt"   # hasil training disalin ke sini
CONFIDENCE = 0.5        # minimal tingkat keyakinan (0.0 - 1.0) agar daun dianggap terdeteksi
KAMERA = 0              # 0 = webcam laptop, 1 = kamera USB kedua, dst.
LEBAR_KAMERA = 640
TINGGI_KAMERA = 480


# ---------------------------------------------------------------
# 4. WEBSITE
# ---------------------------------------------------------------
HOST = "127.0.0.1"      # ganti "0.0.0.0" agar bisa dibuka dari HP di jaringan WiFi yang sama
PORT = 5000
NAMA_LOKASI = "Lab Merdeka UNESA, belakang Rektorat"

# Jendela sorotan (foto pohon + keterangan) yang muncul otomatis saat daun dikenali
SOROTAN_TUTUP_OTOMATIS = 15   # detik sampai sorotan menutup sendiri, 0 = tidak menutup sendiri

# File berisi data edukasi tiap pohon
FILE_DATA_POHON = FOLDER_PROYEK / "data" / "pohon.json"
