"""
DATA POHON
==========
Fungsi kecil untuk membaca data edukasi pohon dari data/pohon.json
dan mencocokkannya dengan nama kelas hasil deteksi YOLO.
"""

import json

import pengaturan as cfg


def buat_kunci(nama_kelas):
    """Ubah nama kelas jadi kunci yang seragam. Contoh: 'Jambu Air' -> 'jambu_air'."""
    return nama_kelas.strip().lower().replace(" ", "_").replace("-", "_")


def muat_data_pohon():
    """Baca seluruh data pohon dari file JSON."""
    if not cfg.FILE_DATA_POHON.exists():
        return {}
    with open(cfg.FILE_DATA_POHON, encoding="utf-8") as f:
        return json.load(f)


def simpan_data_pohon(data):
    """Tulis data pohon ke file JSON (rapi dan bisa dibaca manusia)."""
    cfg.FILE_DATA_POHON.parent.mkdir(parents=True, exist_ok=True)
    with open(cfg.FILE_DATA_POHON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def template_pohon(nama_kelas):
    """Isian kosong untuk pohon yang belum punya data edukasi."""
    kunci = buat_kunci(nama_kelas)
    return {
        "nama": nama_kelas.replace("_", " ").title(),
        "nama_latin": "",
        "nama_lain": "",
        "deskripsi": "",
        "klasifikasi": {
            "kingdom": "Plantae",
            "divisi": "",
            "kelas": "",
            "ordo": "",
            "famili": "",
            "genus": "",
        },
        "asal": "",
        "habitat": "",
        "tinggi": "",
        "tinggi_maks": 0,
        "profil_daun": {"jenis": "", "bentuk": "", "tepi": ""},
        "ciri_daun": [],
        "ciri_pohon": "",
        "bunga": "",
        "buah_biji": "",
        "perkembangbiakan": [],
        "manfaat": [],
        "fakta_unik": "",
        "petunjuk": "",
        "kuis": [],
        "lokasi": cfg.NAMA_LOKASI,
        "galeri": {
            "pohon": f"{kunci}_pohon.jpg",
            "daun": f"{kunci}_daun.jpg",
            "bunga": f"{kunci}_bunga.jpg",
            "buah": f"{kunci}_buah.jpg",
        },
    }


def lengkapi_data_pohon(daftar_kelas):
    """
    Tambahkan isian kosong untuk kelas dataset yang belum ada di pohon.json.
    Mengembalikan (kelas_baru, contoh_tidak_terpakai).
    """
    data = muat_data_pohon()
    kunci_dataset = [buat_kunci(k) for k in daftar_kelas]

    kelas_baru = []
    for nama_kelas, kunci in zip(daftar_kelas, kunci_dataset):
        if kunci not in data:
            data[kunci] = template_pohon(nama_kelas)
            kelas_baru.append(nama_kelas)

    contoh_tidak_terpakai = [k for k in data if k not in kunci_dataset]
    if kelas_baru:
        simpan_data_pohon(data)
    return kelas_baru, contoh_tidak_terpakai
