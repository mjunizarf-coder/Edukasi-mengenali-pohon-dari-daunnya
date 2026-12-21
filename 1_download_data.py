"""
LANGKAH 1 - DOWNLOAD DATASET DARI ROBOFLOW
==========================================
Jalankan:  python 1_download_data.py

Yang dilakukan:
1. Download dataset daun (format YOLOv8) ke folder  dataset/
2. Merapikan path di data.yaml agar bisa langsung dipakai training
3. Menambahkan isian kosong di data/pohon.json untuk pohon yang belum punya data
"""
import yaml
from roboflow import Roboflow

import pengaturan as cfg
from data_pohon import lengkapi_data_pohon


def download_dataset():
    if (cfg.FOLDER_DATASET / "data.yaml").exists():
        print(f"Dataset sudah ada di {cfg.FOLDER_DATASET}, download dilewati.")
        print("Hapus folder itu jika ingin download ulang.\n")
        return

    if not cfg.ROBOFLOW_API_KEY:
        raise SystemExit(
            "API key Roboflow belum diisi.\n"
            "Salin file .env.example menjadi .env, lalu isi ROBOFLOW_API_KEY=api_key_kamu\n"
            "API key ada di Roboflow: Settings > API Keys.")

    rf = Roboflow(api_key=cfg.ROBOFLOW_API_KEY)
    project = rf.workspace(cfg.ROBOFLOW_WORKSPACE).project(cfg.ROBOFLOW_PROJECT)
    version = project.version(cfg.ROBOFLOW_VERSION)
    version.download("yolov8", location=str(cfg.FOLDER_DATASET))


def rapikan_data_yaml():
    """Ubah path di data.yaml menjadi path lengkap agar YOLO tidak salah folder."""
    file_yaml = cfg.FOLDER_DATASET / "data.yaml"
    with open(file_yaml, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    folder = cfg.FOLDER_DATASET
    data["path"] = str(folder)
    data["train"] = "train/images"
    # Jika dataset tidak punya folder valid, pakai data train untuk validasi
    data["val"] = "valid/images" if (folder / "valid" / "images").exists() else "train/images"
    if (folder / "test" / "images").exists():
        data["test"] = "test/images"
    else:
        data.pop("test", None)

    with open(file_yaml, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)

    nama_kelas = data["names"]
    if isinstance(nama_kelas, dict):          # kadang ditulis {0: 'a', 1: 'b'}
        nama_kelas = list(nama_kelas.values())
    return nama_kelas


def hitung_gambar(nama_folder):
    folder = cfg.FOLDER_DATASET / nama_folder / "images"
    return len(list(folder.glob("*"))) if folder.exists() else 0


if __name__ == "__main__":
    download_dataset()
    daftar_kelas = rapikan_data_yaml()

    print("=" * 50)
    print("DATASET SIAP")
    print("=" * 50)
    print(f"Gambar train : {hitung_gambar('train')}")
    print(f"Gambar valid : {hitung_gambar('valid')}")
    print(f"Gambar test  : {hitung_gambar('test')}")
    print(f"Jumlah kelas : {len(daftar_kelas)}")
    for i, nama in enumerate(daftar_kelas):
        print(f"  {i}. {nama}")

    kelas_baru, tidak_terpakai = lengkapi_data_pohon(daftar_kelas)
    if kelas_baru:
        print("\nPohon berikut belum punya data edukasi, isian kosong sudah dibuat di data/pohon.json:")
        for nama in kelas_baru:
            print(f"  - {nama}")
    if tidak_terpakai:
        print("\nData contoh berikut tidak ada di dataset (boleh dihapus dari data/pohon.json):")
        for kunci in tidak_terpakai:
            print(f"  - {kunci}")

    print("\nLanjutkan dengan:  python 2_train_yolo.py")
