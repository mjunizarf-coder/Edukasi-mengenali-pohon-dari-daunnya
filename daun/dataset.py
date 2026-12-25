"""Persiapkan data YOLO tanpa mengubah foto, label, atau YAML sumber."""

import yaml

import pengaturan as cfg

from .katalog import lengkapi_data_pohon

EKSTENSI = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def unduh_jika_perlu():
    folder = cfg.FOLDER_DATASET
    if (folder / "data.yaml").is_file():
        return
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(
            f"Folder {folder} sudah terisi tetapi data.yaml tidak ada. Periksa lokasi ekstraksi."
        )
    if not cfg.ROBOFLOW_API_KEY:
        raise SystemExit(
            "Ekstrak Dataset_Lama_UNESA.zip di folder proyek atau isi ROBOFLOW_API_KEY di .env untuk mengunduh."
        )
    try:
        from roboflow import Roboflow
    except ImportError as exc:
        raise SystemExit(
            "Untuk mengunduh, pasang requirements/roboflow.txt di lingkungan terpisah. Lihat docs/pelatihan.md."
        ) from exc
    rf = Roboflow(api_key=cfg.ROBOFLOW_API_KEY)
    proyek = rf.workspace(cfg.ROBOFLOW_WORKSPACE).project(cfg.ROBOFLOW_PROJECT)
    proyek.version(cfg.ROBOFLOW_VERSION).download("yolov8", location=str(folder))


def hitung_gambar(bagian):
    folder = cfg.FOLDER_DATASET / bagian / "images"
    return sum(f.is_file() and f.suffix.lower() in EKSTENSI for f in folder.glob("*"))


def siapkan_dataset():
    folder = cfg.FOLDER_DATASET.resolve()
    sumber = folder / "data.yaml"
    if not sumber.is_file():
        raise SystemExit(
            "dataset/data.yaml belum ditemukan. Jalankan python 1_download_data.py dulu."
        )
    data = yaml.safe_load(sumber.read_text(encoding="utf-8"))
    nama = data["names"]
    if isinstance(nama, dict):
        nama = [value for _, value in sorted(nama.items(), key=lambda item: int(item[0]))]
    if not nama or len(nama) != data.get("nc", len(nama)):
        raise SystemExit("Jumlah nama kelas tidak sesuai dengan data.yaml.")
    data["path"] = str(folder)
    for kunci, bagian in (("train", "train"), ("val", "valid"), ("test", "test")):
        if not hitung_gambar(bagian):
            if kunci == "test":
                data.pop(kunci, None)
                continue
            raise SystemExit(
                f"Tidak ada gambar di dataset/{bagian}/images. Periksa folder dataset."
            )
        data[kunci] = f"{bagian}/images"
    tujuan = folder / "data_lokal.yaml"
    tujuan.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return tujuan, [str(n) for n in nama]


def main():
    unduh_jika_perlu()
    lokasi, kelas = siapkan_dataset()
    print(f"Konfigurasi lokal: {lokasi}")
    for bagian in ("train", "valid", "test"):
        print(f"Gambar {bagian}: {hitung_gambar(bagian)}")
    for i, nama in enumerate(kelas):
        print(f"  {i}. {nama}")
    # ID 0 pada data lama tidak memiliki nama spesies. Pertahankan di YOLO saja.
    baru, lainnya = lengkapi_data_pohon([n for n in kelas if n != "0"])
    if baru:
        print("Lengkapi data/pohon.json untuk:", ", ".join(baru))
    if lainnya:
        print("Entri katalog di luar dataset:", ", ".join(lainnya))
    print("Untuk melatih ulang, jalankan python 2_train_yolo.py")
