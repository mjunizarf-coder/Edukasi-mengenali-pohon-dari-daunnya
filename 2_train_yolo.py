"""
LANGKAH 2 - TRAINING YOLOv8
===========================
Jalankan:  python 2_train_yolo.py

Yang dilakukan:
1. Memuat model YOLOv8 bawaan (sudah pintar mengenali objek umum)
2. Melatihnya ulang dengan dataset daun (transfer learning)
3. Menyalin model terbaik ke  model/best.pt  agar dipakai website
"""
import shutil

from ultralytics import YOLO

import pengaturan as cfg


def train():
    file_yaml = cfg.FOLDER_DATASET / "data.yaml"
    if not file_yaml.exists():
        print("data.yaml tidak ditemukan. Jalankan dulu:  python 1_download_data.py")
        return

    model = YOLO(cfg.MODEL_AWAL)
    model.train(
        data=str(file_yaml),
        epochs=cfg.EPOCHS,
        imgsz=cfg.UKURAN_GAMBAR,
        batch=cfg.BATCH,
        device=cfg.DEVICE,
        patience=cfg.PATIENCE,
        project=str(cfg.FOLDER_HASIL_TRAINING),
        name=cfg.NAMA_TRAINING,
        exist_ok=True,      # timpa folder training lama dengan nama yang sama
    )

    # Salin model terbaik ke folder model/
    model_terbaik = model.trainer.best
    cfg.MODEL_DETEKSI.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(model_terbaik, cfg.MODEL_DETEKSI)

    print("=" * 50)
    print("TRAINING SELESAI")
    print("=" * 50)
    print(f"Grafik & hasil evaluasi : {model.trainer.save_dir}")
    print(f"Model untuk deteksi     : {cfg.MODEL_DETEKSI}")
    print("\nLanjutkan dengan:  python 3_run_yolo.py   atau   python 4_run_website.py")


# Wajib di Windows agar proses training (multiprocessing) tidak error
if __name__ == "__main__":
    train()
