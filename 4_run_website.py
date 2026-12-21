"""
LANGKAH 4 - WEBSITE EDUKASI POHON
=================================
Jalankan:  python 4_run_website.py
Lalu buka: http://127.0.0.1:5000

Alur kerja:
- /video    : kamera dibaca OpenCV, dideteksi YOLO, lalu dikirim ke browser sebagai video
- /deteksi  : browser menanyakan "daun apa yang sedang terlihat?" setiap 0,7 detik
- /unggah   : cadangan jika kamera bermasalah, deteksi dari foto yang diunggah
- Data edukasi diambil dari data/pohon.json
- Mode tebak-tebakan: kotak deteksi digambar tanpa nama pohon (label=0)
  supaya jawabannya tidak bocor sebelum pemain menjawab
"""
import base64
import sys
import threading
import time

import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request
from ultralytics import YOLO

import pengaturan as cfg
from data_pohon import buat_kunci, muat_data_pohon

if not cfg.MODEL_DETEKSI.exists():
    print("Model belum ada. Jalankan dulu:  python 2_train_yolo.py")
    sys.exit(1)

app = Flask(__name__)
model = YOLO(str(cfg.MODEL_DETEKSI))
kunci_model = threading.Lock()          # agar model tidak dipakai dua proses sekaligus
deteksi_terakhir = {"ada": False, "waktu": 0}


# ---------------------------------------------------------------
# Fungsi bantu
# ---------------------------------------------------------------
def deteksi(gambar, tampil_label=True):
    """Deteksi daun. Kembalikan (gambar berkotak, info daun dengan keyakinan tertinggi).
    tampil_label=False: kotak tanpa nama pohon, dipakai saat mode tebak-tebakan."""
    with kunci_model:
        hasil = model.predict(gambar, conf=cfg.CONFIDENCE, verbose=False)[0]

    info = {"ada": False}
    if len(hasil.boxes) > 0:
        terbaik = int(hasil.boxes.conf.argmax())
        nama_kelas = hasil.names[int(hasil.boxes.cls[terbaik])]
        info = {
            "ada": True,
            "kelas": nama_kelas,
            "kunci": buat_kunci(nama_kelas),
            "keyakinan": round(float(hasil.boxes.conf[terbaik]), 2),
        }
    return hasil.plot(labels=tampil_label, conf=tampil_label), info


def ke_jpg(gambar):
    return cv2.imencode(".jpg", gambar)[1].tobytes()


def potongan_video(gambar):
    """Bungkus satu gambar JPG agar bisa dikirim sebagai bagian dari video."""
    return b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + ke_jpg(gambar) + b"\r\n"


def gambar_pesan(teks):
    """Gambar hitam berisi pesan, dipakai saat kamera tidak bisa dibuka."""
    gambar = np.zeros((cfg.TINGGI_KAMERA, cfg.LEBAR_KAMERA, 3), dtype=np.uint8)
    cv2.putText(gambar, teks, (30, cfg.TINGGI_KAMERA // 2),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    return gambar


def alirkan_kamera(tampil_label=True):
    """Baca kamera terus-menerus, deteksi tiap frame, kirim ke browser."""
    global deteksi_terakhir
    kamera = cv2.VideoCapture(cfg.KAMERA)
    kamera.set(cv2.CAP_PROP_FRAME_WIDTH, cfg.LEBAR_KAMERA)
    kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, cfg.TINGGI_KAMERA)
    try:
        while True:
            berhasil, frame = kamera.read()
            if not berhasil:
                yield potongan_video(gambar_pesan("Kamera tidak ditemukan"))
                break
            gambar, info = deteksi(frame, tampil_label)
            info["waktu"] = time.time()
            deteksi_terakhir = info
            yield potongan_video(gambar)
    finally:
        kamera.release()     # kamera dilepas saat browser berhenti menonton


# ---------------------------------------------------------------
# Halaman dan alamat website
# ---------------------------------------------------------------
@app.route("/")
def beranda():
    # Data dibaca ulang tiap halaman dibuka, jadi perubahan pohon.json langsung terlihat
    return render_template(
        "index.html",
        data_pohon=muat_data_pohon(),
        lokasi=cfg.NAMA_LOKASI,
        tutup_otomatis=cfg.SOROTAN_TUTUP_OTOMATIS,
    )


@app.route("/video")
def video():
    tampil_label = request.args.get("label", "1") != "0"
    return Response(alirkan_kamera(tampil_label), mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/deteksi")
def status_deteksi():
    info = dict(deteksi_terakhir)
    # Jika 1,5 detik terakhir tidak ada daun, anggap kosong
    if time.time() - info.get("waktu", 0) > 1.5:
        info = {"ada": False}
    return jsonify(info)


@app.route("/unggah", methods=["POST"])
def unggah():
    file = request.files.get("foto")
    if file is None:
        return jsonify({"error": "Pilih foto daun terlebih dahulu."}), 400

    gambar = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
    if gambar is None:
        return jsonify({"error": "File bukan gambar. Gunakan foto JPG atau PNG."}), 400

    tampil_label = request.form.get("label", "1") != "0"
    gambar_hasil, info = deteksi(gambar, tampil_label)
    info["gambar"] = "data:image/jpeg;base64," + base64.b64encode(ke_jpg(gambar_hasil)).decode()
    return jsonify(info)


def cek_foto_pohon():
    """Beri tahu foto mana yang belum disimpan di static/foto/."""
    folder_foto = cfg.FOLDER_PROYEK / "static" / "foto"
    belum_ada = []
    for pohon in muat_data_pohon().values():
        nama_file = list((pohon.get("galeri") or {}).values()) + [pohon.get("foto")]
        belum_ada += [f for f in nama_file if f and not (folder_foto / f).exists()]
    if belum_ada:
        print(f"{len(belum_ada)} foto belum ada di static/foto/ (website memakai ilustrasi).")
        print("  Contoh: " + ", ".join(belum_ada[:6]) + (" ..." if len(belum_ada) > 6 else ""))


if __name__ == "__main__":
    cek_foto_pohon()
    print(f"Website berjalan di  http://{cfg.HOST}:{cfg.PORT}")
    print("Tekan Ctrl+C untuk berhenti.")
    app.run(host=cfg.HOST, port=cfg.PORT, debug=False, threaded=True)
