"""API Flask untuk video, status deteksi dan unggahan foto."""

import base64
import time

import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request

import pengaturan as cfg

from .inferensi import Detektor
from .kamera import buka_kamera
from .katalog import muat_data_pohon


def ke_jpg(gambar):
    return cv2.imencode(".jpg", gambar)[1].tobytes()


def potongan_video(gambar):
    """Bungkus satu gambar JPG agar bisa dikirim sebagai bagian dari video."""
    return b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + ke_jpg(gambar) + b"\r\n"


def gambar_pesan(teks):
    """Gambar hitam berisi pesan, dipakai saat kamera tidak bisa dibuka."""
    gambar = np.zeros((cfg.TINGGI_KAMERA, cfg.LEBAR_KAMERA, 3), dtype=np.uint8)
    cv2.putText(
        gambar,
        teks,
        (30, cfg.TINGGI_KAMERA // 2),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2,
    )
    return gambar


def buat_aplikasi(detektor=None):
    """Tiap instance aplikasi memiliki model dan status kamera sendiri."""
    app = Flask(
        __name__,
        template_folder=str(cfg.FOLDER_PROYEK / "templates"),
        static_folder=str(cfg.FOLDER_PROYEK / "static"),
        static_url_path="/static",
    )
    if detektor is None:
        detektor = Detektor()
    deteksi_terakhir = {"ada": False, "waktu": 0}

    def deteksi(gambar, tampil_label):
        hasil, info = detektor.prediksi(gambar)
        if info["ada"]:
            info["keyakinan"] = round(info["keyakinan"], 2)
        return hasil.plot(labels=tampil_label, conf=tampil_label), info

    def alirkan_kamera(tampil_label):
        nonlocal deteksi_terakhir
        with buka_kamera() as kamera:
            while True:
                berhasil, frame = kamera.read()
                if not berhasil:
                    yield potongan_video(gambar_pesan("Kamera tidak ditemukan"))
                    break
                gambar, info = deteksi(frame, tampil_label)
                info["waktu"] = time.time()
                deteksi_terakhir = info
                yield potongan_video(gambar)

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
        return Response(
            alirkan_kamera(tampil_label), mimetype="multipart/x-mixed-replace; boundary=frame"
        )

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

        isi = file.read()
        gambar = cv2.imdecode(np.frombuffer(isi, np.uint8), cv2.IMREAD_COLOR) if isi else None
        if gambar is None:
            return jsonify({"error": "File bukan gambar. Gunakan foto JPG atau PNG."}), 400

        tampil_label = request.form.get("label", "1") != "0"
        gambar_hasil, info = deteksi(gambar, tampil_label)
        info["gambar"] = "data:image/jpeg;base64," + base64.b64encode(ke_jpg(gambar_hasil)).decode()
        return jsonify(info)

    return app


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


def main():
    app = buat_aplikasi()
    cek_foto_pohon()
    print(f"Website berjalan di  http://{cfg.HOST}:{cfg.PORT}")
    app.run(host=cfg.HOST, port=cfg.PORT, debug=False, threaded=True)
