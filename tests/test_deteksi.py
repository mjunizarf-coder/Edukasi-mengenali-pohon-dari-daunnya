"""Kontrak deteksi yang dipakai oleh ketiga antarmuka."""

import io
import unittest
from unittest.mock import Mock, patch

import cv2
import numpy as np
from ultralytics.engine.results import Boxes

from daun.inferensi import Detektor, ringkas
from daun.kamera import buka_kamera
from daun.katalog import buat_kunci, muat_data_pohon
from daun.web import buat_aplikasi


class TestDeteksi(unittest.TestCase):
    def setUp(self):
        self.gambar = np.zeros((64, 64, 3), dtype=np.uint8)
        self.hasil = Mock()
        self.hasil.names = {1: "jati", 2: "bakau hitam"}
        self.hasil.boxes = Boxes(
            np.array([[0, 0, 10, 10, 0.55, 1], [3, 2, 40, 36, 0.916, 2]]), self.gambar.shape[:2]
        )
        self.hasil.plot.return_value = self.gambar
        self.model = Mock()
        self.model.predict.return_value = [self.hasil]
        self.detektor = Detektor(self.model)
        self.klien = buat_aplikasi(self.detektor).test_client()

    def test_tanpa_objek(self):
        self.hasil.boxes = []
        self.assertEqual(ringkas(self.hasil), {"ada": False})

    def test_pilih_tertinggi(self):
        _, info = self.detektor.prediksi(self.gambar)
        self.model.predict.assert_called_once_with(self.gambar, conf=0.5, verbose=False)
        self.assertEqual(
            info, dict(ada=True, kelas="bakau hitam", kunci="bakau_hitam", keyakinan=0.916)
        )

    def test_beranda_dan_status_awal(self):
        self.assertIn(b"Unggah foto daun", self.klien.get("/").data)
        self.assertEqual(self.klien.get("/deteksi").json, {"ada": False})

    def test_unggah(self):
        for label in ("0", "1"):
            with self.subTest(label=label):
                foto = io.BytesIO(cv2.imencode(".jpg", self.gambar)[1].tobytes())
                respons = self.klien.post(
                    "/unggah", data={"foto": (foto, "daun.jpg"), "label": label}
                )
                self.assertEqual(respons.status_code, 200)
                self.assertEqual(respons.json["keyakinan"], 0.92)
                self.assertTrue(respons.json["gambar"].startswith("data:image/jpeg;base64,"))
                self.hasil.plot.assert_called_with(labels=label == "1", conf=label == "1")

    def test_unggah_tidak_valid(self):
        for isi in (None, b"", b"bukan foto"):
            data = {} if isi is None else {"foto": (io.BytesIO(isi), "daun.jpg")}
            respons = self.klien.post("/unggah", data=data)
            self.assertEqual(respons.status_code, 400)
            self.assertIn("error", respons.json)
        self.model.predict.assert_not_called()

    @patch("daun.kamera.cv2.VideoCapture")
    def test_kamera_dilepas_saat_galat(self, kamera):
        with self.assertRaises(RuntimeError), buka_kamera():
            raise RuntimeError
        kamera.return_value.release.assert_called_once()

    @patch("daun.kamera.cv2.VideoCapture")
    def test_stream_dan_kedaluwarsa(self, kamera):
        kamera.return_value.read.return_value = (True, self.gambar)
        with self.klien.get("/video?label=0") as respons:
            self.assertTrue(next(iter(respons.response)).startswith(b"--frame"))
            self.assertEqual(self.klien.get("/deteksi").json["kunci"], "bakau_hitam")
            with patch("daun.web.time.time", return_value=10**11):
                self.assertFalse(self.klien.get("/deteksi").json["ada"])
        kamera.return_value.release.assert_called_once()

    def test_model_asli(self):
        hasil, _ = Detektor().prediksi(self.gambar)
        self.assertEqual(hasil.names[0], "0")
        self.assertEqual(
            {buat_kunci(v) for i, v in hasil.names.items() if i}, set(muat_data_pohon())
        )
