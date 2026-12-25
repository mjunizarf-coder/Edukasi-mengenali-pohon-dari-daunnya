"""Akses kamera lokal untuk OpenCV dan Flask."""

from contextlib import contextmanager

import cv2

import pengaturan as cfg


@contextmanager
def buka_kamera():
    kamera = cv2.VideoCapture(cfg.KAMERA)
    try:
        kamera.set(cv2.CAP_PROP_FRAME_WIDTH, cfg.LEBAR_KAMERA)
        kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, cfg.TINGGI_KAMERA)
        yield kamera
    finally:
        kamera.release()
