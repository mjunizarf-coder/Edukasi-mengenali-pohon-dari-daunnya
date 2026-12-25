"""Tampilkan deteksi foto dan webcam di jendela OpenCV."""

import argparse

import cv2

from .inferensi import Detektor
from .kamera import buka_kamera
from .katalog import muat_data_pohon


def deteksi(gambar, detektor, data_pohon):
    hasil, info = detektor.prediksi(gambar)
    gambar_hasil = hasil.plot()
    if info["ada"]:
        nama_kelas = info["kelas"]
        keyakinan = info["keyakinan"]
        pohon = data_pohon.get(info["kunci"], {})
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
        print("Jendela OpenCV tidak bisa dibuka. Gunakan python 4_run_website.py.")
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("foto", nargs="?", help="Jika kosong, gunakan kamera di pengaturan.py.")
    args = parser.parse_args()
    detektor = Detektor()
    katalog = muat_data_pohon()

    def lihat(frame):
        tampilkan("Deteksi Daun", deteksi(frame, detektor, katalog))

    try:
        if args.foto:
            gambar = cv2.imread(args.foto)
            if gambar is None:
                raise SystemExit(f"Foto tidak bisa dibaca: {args.foto}")
            lihat(gambar)
            cv2.waitKey(0)
            return
        with buka_kamera() as kamera:
            if not kamera.isOpened():
                raise SystemExit("Kamera tidak ditemukan. Coba ganti KAMERA di pengaturan.py")
            print("Dekatkan daun ke kamera. Tekan q untuk keluar.")
            while True:
                berhasil, frame = kamera.read()
                if not berhasil:
                    break
                lihat(frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        try:
            cv2.destroyAllWindows()
        except cv2.error:
            pass
