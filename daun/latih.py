"""Pelatihan deteksi YOLOv8 dan pemasangan bobot terbaik."""

import shutil
from datetime import datetime
from pathlib import Path

import pengaturan as cfg

from .dataset import siapkan_dataset


def pasang_model(terbaik):
    tujuan = cfg.MODEL_DETEKSI
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    if tujuan.exists():
        waktu = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        cadangan = cfg.FOLDER_HASIL_TRAINING / "cadangan" / f"best-{waktu}.pt"
        cadangan.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(tujuan, cadangan)
        print(f"Cadangan model sebelumnya: {cadangan}")
    sementara = tujuan.with_suffix(".pt.tmp")
    try:
        shutil.copyfile(terbaik, sementara)
        sementara.replace(tujuan)
    finally:
        sementara.unlink(missing_ok=True)


def main():
    file_yaml, _ = siapkan_dataset()
    from ultralytics import YOLO

    awal = cfg.FOLDER_PROYEK / Path(cfg.MODEL_AWAL)
    model = YOLO(str(awal) if awal.is_file() else cfg.MODEL_AWAL)
    model.train(
        data=str(file_yaml),
        epochs=cfg.EPOCHS,
        imgsz=cfg.UKURAN_GAMBAR,
        batch=cfg.BATCH,
        device=cfg.DEVICE,
        patience=cfg.PATIENCE,
        project=str(cfg.FOLDER_HASIL_TRAINING),
        name=cfg.NAMA_TRAINING,
        exist_ok=True,
    )
    pasang_model(model.trainer.best)
    print(f"Grafik dan hasil evaluasi: {model.trainer.save_dir}")
    print(f"Model untuk deteksi: {cfg.MODEL_DETEKSI}")
    print("Lanjutkan dengan python 3_run_yolo.py atau python 4_run_website.py")
