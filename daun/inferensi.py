"""Prediksi bersama untuk OpenCV, Flask, dan Streamlit."""

from threading import Lock

import pengaturan as cfg

from .katalog import buat_kunci


def ringkas(hasil):
    """Ambil kelas dengan keyakinan tertinggi tanpa membulatkan nilai aslinya."""
    if not len(hasil.boxes):
        return {"ada": False}

    terbaik = int(hasil.boxes.conf.argmax())
    nama = hasil.names[int(hasil.boxes.cls[terbaik])]
    return {
        "ada": True,
        "kelas": nama,
        "kunci": buat_kunci(nama),
        "keyakinan": float(hasil.boxes.conf[terbaik]),
    }


class Detektor:
    def __init__(self, model=None):
        if model is None:
            if not cfg.MODEL_DETEKSI.is_file():
                raise FileNotFoundError(
                    f"Model belum ditemukan di {cfg.MODEL_DETEKSI}. Ekstrak ulang paket proyek."
                )
            from ultralytics import YOLO

            model = YOLO(str(cfg.MODEL_DETEKSI))
        self.model = model
        self._kunci = Lock()

    def prediksi(self, gambar):
        """Prediktor YOLO menyimpan status internal, jadi akses per model diurutkan."""
        with self._kunci:
            hasil = self.model.predict(gambar, conf=cfg.CONFIDENCE, verbose=False)[0]
        return hasil, ringkas(hasil)
