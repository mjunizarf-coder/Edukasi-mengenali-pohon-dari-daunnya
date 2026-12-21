"""
LANGKAH 3 - TES DETEKSI YOLO (tanpa website)
============================================
Jalankan dengan webcam :  python 3_run_yolo.py
Jalankan dengan foto   :  python 3_run_yolo.py foto_daun.jpg

Tekan tombol  q  untuk keluar.
"""
import sys

import cv2
from ultralytics import YOLO

import pengaturan as cfg
from data_pohon import buat_kunci, muat_data_pohon

if not cfg.MODEL_DETEKSI.exists():
    print("Model belum ada. Jalankan dulu:  python 2_train_yolo.py")
    sys.exit(1)

model = YOLO(str(cfg.MODEL_DETEKSI))
data_pohon = muat_data_pohon()


def deteksi(gambar):
    """Deteksi daun pada satu gambar, kembalikan gambar yang sudah diberi kotak."""
    hasil = model.predict(gambar, conf=cfg.CONFIDENCE, verbose=False)[0]
    gambar_hasil = hasil.plot()  # gambar + kotak + label

    if len(hasil.boxes) > 0:
        # Ambil daun dengan tingkat keyakinan paling tinggi
        terbaik = int(hasil.boxes.conf.argmax())
        nama_kelas = hasil.names[int(hasil.boxes.cls[terbaik])]
        keyakinan = float(hasil.boxes.conf[terbaik])

        pohon = data_pohon.get(buat_kunci(nama_kelas), {})
        teks = f"{pohon.get('nama', nama_kelas)}  {keyakinan:.0%}"
        if pohon.get("nama_latin"):
            teks += f"  ({pohon['nama_latin']})"

        cv2.rectangle(gambar_hasil, (0, 0), (gambar_hasil.shape[1], 40), (40, 70, 30), -1)
        cv2.putText(gambar_hasil, teks, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    return gambar_hasil


def tampilkan(judul, gambar):
    try:
        cv2.imshow(judul, gambar)
    except cv2.error:
        print("Jendela OpenCV tidak bisa dibuka. Lihat bagian 'Masalah umum' di README.")
        sys.exit(1)


def jalankan_foto(path_foto):
    gambar = cv2.imread(path_foto)
    if gambar is None:
        print(f"Foto tidak bisa dibaca: {path_foto}")
        return
    tampilkan("Deteksi Daun", deteksi(gambar))
    cv2.waitKey(0)


def jalankan_webcam():
    kamera = cv2.VideoCapture(cfg.KAMERA)
    kamera.set(cv2.CAP_PROP_FRAME_WIDTH, cfg.LEBAR_KAMERA)
    kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, cfg.TINGGI_KAMERA)
    if not kamera.isOpened():
        print("Kamera tidak ditemukan. Coba ganti KAMERA di pengaturan.py")
        return

    print("Dekatkan daun ke kamera. Tekan q untuk keluar.")
    while True:
        berhasil, frame = kamera.read()
        if not berhasil:
            break
        tampilkan("Deteksi Daun", deteksi(frame))
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    kamera.release()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        jalankan_foto(sys.argv[1])
    else:
        jalankan_webcam()
    cv2.destroyAllWindows()
