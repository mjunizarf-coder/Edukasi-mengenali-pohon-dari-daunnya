"""Tes tanpa webcam, koneksi eksternal, atau penulisan database pengguna."""

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

import pengaturan as cfg
from daun.streamlit_ui import database
from tools import unduh_foto_pohon as galeri


class TestAntarmuka(unittest.TestCase):
    def test_streamlit_skor_dan_statistik(self):
        riwayat = pd.DataFrame(
            [dict(kunci_pohon="jati", waktu="2026-01-01", keyakinan=0.9, sumber="unggah")]
        )
        skor = pd.DataFrame([dict(nama="Tes", kunci_pohon="jati", bintang=4)])
        with (
            patch.object(database, "ambil_skor", return_value=skor),
            patch.object(database, "ambil_riwayat", return_value=riwayat),
            patch.object(database, "nama_database", return_value="Tes"),
        ):
            app = AppTest.from_file(
                str(cfg.FOLDER_PROYEK / "streamlit_app.py"), default_timeout=45
            ).run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.dataframe), 2)
            self.assertEqual(app.metric[0].value, "1")
            app.radio[0].set_value("Unggah foto").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.get("file_uploader")), 1)

    def test_kredit_galeri_tetap_lengkap(self):
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "kredit.csv"
            file.write_bytes(galeri.FILE_KREDIT.read_bytes())
            foto = dict(dipakai=True, sumber="Uji", pemotret="Tes", lisensi="Uji", tautan="")
            with patch.multiple(galeri, FILE_KREDIT=file, FOLDER_FOTO=Path(tmp)):
                galeri.tulis_kredit({"jati": {"daun": [foto]}})
            with file.open(encoding="utf-8", newline="") as f:
                daftar = {r["file"]: r["pemotret"] for r in csv.DictReader(f)}
            self.assertEqual(daftar["jati_daun.jpg"], "Tes")
            self.assertEqual(set(daftar), {p.name for p in galeri.FOLDER_FOTO.glob("*.jpg")})
