import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd
import yaml

import pengaturan as cfg
from daun.dataset import siapkan_dataset
from daun.katalog import muat_data_pohon
from daun.latih import pasang_model
from daun.streamlit_ui.database import papan_peringkat
from daun.streamlit_ui.permainan import buat_soal, buat_soal_bonus


class TestData(unittest.TestCase):
    def test_galeri_dan_permainan(self):
        data = muat_data_pohon()
        self.assertEqual(len(data), 14)
        for nama, pohon in data.items():
            with self.subTest(nama=nama):
                for foto in pohon["galeri"].values():
                    self.assertTrue((cfg.FOLDER_PROYEK / "static" / "foto" / foto).is_file(), foto)
                for soal in buat_soal(nama, data) + buat_soal_bonus(nama, data):
                    self.assertEqual(sum(p["benar"] for p in soal["pilihan"]), 1)

    def test_hanya_skor_terbaik_per_pohon(self):
        skor = pd.DataFrame(
            [("Ana", "jati", 1), ("Ana", "jati", 4), ("Ana", "matoa", 3)],
            columns=["nama", "kunci_pohon", "bintang"],
        )
        self.assertEqual(
            papan_peringkat(skor).to_dict("records"), [dict(nama="Ana", pohon=2, bintang=7)]
        )

    def test_lokasi_portabel(self):
        with TemporaryDirectory() as tmp, patch.object(cfg, "FOLDER_DATASET", Path(tmp)):
            folder = Path(tmp)
            sumber = folder / "data.yaml"
            isi = "names: ['0', 'jati']\nnc: 2\npath: D:/lokasi-lama\n"
            sumber.write_text(isi)
            for split in ["train", "valid"]:
                target = folder / split / "images"
                target.mkdir(parents=True)
                (target / "foto.jpg").touch()
            lokal, nama = siapkan_dataset()
            data = yaml.safe_load(lokal.read_text(encoding="utf-8"))
            self.assertEqual(nama, ["0", "jati"])
            self.assertEqual(Path(data["path"]), folder.resolve())
            self.assertEqual(data["val"], "valid/images")
            self.assertNotIn("test", data)
            self.assertEqual(sumber.read_text(), isi)
            (folder / "valid/images/foto.jpg").unlink()
            with self.assertRaises(SystemExit):
                siapkan_dataset()

    def test_cadangan_model(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            awal = folder / "model.pt"
            awal.write_bytes(b"lama")
            baru = folder / "baru.pt"
            baru.write_bytes(b"baru")
            with patch.multiple(cfg, MODEL_DETEKSI=awal, FOLDER_HASIL_TRAINING=folder):
                pasang_model(baru)
                self.assertEqual(awal.read_bytes(), b"baru")
                self.assertEqual(next((folder / "cadangan").glob("*.pt")).read_bytes(), b"lama")
