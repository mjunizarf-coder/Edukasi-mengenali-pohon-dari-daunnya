"""
UNDUH FOTO POHON UNTUK WEBSITE
==============================
Mencari dan mengunduh foto pohon, daun, bunga, serta buah/biji untuk 14 pohon
di data/pohon.json dari dua sumber foto berlisensi terbuka:
  - iNaturalist         : foto pengamatan yang sudah diverifikasi, diurutkan dari yang paling disukai
  - Wikimedia Commons   : foto ensiklopedia berlisensi Creative Commons

Hasil:
  pilihan_foto/index.html          <- buka di browser untuk melihat semua kandidat foto
  pilihan_foto/<pohon>/<bagian>_N.jpg
  static/foto/<pohon>_<bagian>.jpg <- kandidat nomor 1 langsung dipakai website
  static/foto/SUMBER_FOTO.csv      <- nama pemotret dan lisensi setiap foto yang dipakai

Cara pakai (jalankan dari folder proyek, butuh internet):
  python tools/unduh_foto_pohon.py                       semua pohon, 6 kandidat per bagian
  python tools/unduh_foto_pohon.py --pohon jati nangka   hanya pohon tertentu
  python tools/unduh_foto_pohon.py --jumlah 10           lebih banyak kandidat
  python tools/unduh_foto_pohon.py --ulang               cari ulang walaupun kandidat sudah ada
  python tools/unduh_foto_pohon.py --pilih jati daun 3   ganti foto daun jati dengan kandidat nomor 3

Bagian foto: pohon, daun, bunga, buah
Waktu: sekitar 10 menit untuk 14 pohon (situs foto membatasi kecepatan permintaan).
"""

import argparse
import csv
import html
import json
import re
import shutil
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

FOLDER = Path(__file__).resolve().parents[1]
FILE_DATA = FOLDER / "data" / "pohon.json"
FOLDER_PILIHAN = FOLDER / "pilihan_foto"
FOLDER_FOTO = FOLDER / "static" / "foto"
FILE_SUMBER = FOLDER_PILIHAN / "sumber.json"
FILE_KREDIT = FOLDER_FOTO / "SUMBER_FOTO.csv"

BAGIAN = {"pohon": "Pohon", "daun": "Daun", "bunga": "Bunga", "buah": "Buah dan biji"}
UKURAN_MAKS = 1600  # sisi terpanjang foto yang disimpan (piksel)
UKURAN_MIN = 700  # foto lebih kecil dari ini dilewati
JEDA_API = 1.0  # detik antar permintaan, sesuai aturan iNaturalist
PENGENAL = "KenaliPohonDariDaun/1.0 (proyek akademik Universitas Negeri Surabaya)"

# Kata kunci pencarian yang berbeda dari nama latin di pohon.json
CARI_KHUSUS = {
    "glodokan": {"commons": "Polyalthia longifolia"},  # di Commons masih banyak memakai nama lama
    "pisang": {"commons": "banana", "kata": {"pohon": "plant"}},
    "bakau_hitam": {"kata": {"buah": "propagules", "pohon": "mangrove"}},
    "melinjo": {"kata": {"bunga": "strobili", "buah": "seeds"}},
    "melati_tempel": {"kata": {"pohon": "shrub"}},
}
KATA_COMMONS = {"pohon": "tree", "daun": "leaves", "bunga": "flowers", "buah": "fruit"}

# Anotasi fenologi iNaturalist: (term_id, term_value_id), dicoba berurutan
ANOTASI_INAT = {
    "pohon": [None],
    "daun": [(36, 38), (12, 21), None],  # daun hijau, lalu "tidak berbunga", lalu tanpa filter
    "bunga": [(12, 13), None],  # sedang berbunga
    "buah": [(12, 14), None],  # sedang berbuah
}
# Commons dulu untuk foto pohon utuh (lebih sering foto pemandangan pohon),
# iNaturalist dulu untuk daun, bunga, buah (ada anotasi fenologi).
URUTAN_SUMBER = {
    "pohon": ["commons", "inat"],
    "daun": ["inat", "commons"],
    "bunga": ["inat", "commons"],
    "buah": ["inat", "commons"],
}
# Judul file Commons yang mengandung kata ini dilewati (gambar herbarium, lukisan, peta, kayu olahan)
KATA_TERLARANG = re.compile(
    r"\b(herbarium|specimens?|illustrations?|drawings?|plates?|lithograph|painting|maps?|stamps?|"
    r"k(ö|o)hler|blanco|furniture|timber|lumber|logo|diagram|chart)\b"
)


# ---------------------------------------------------------------
# Akses internet
# ---------------------------------------------------------------
def ambil_json(alamat, param):
    """GET ke API lalu kembalikan JSON. Mengembalikan None jika gagal."""
    url = alamat + "?" + urllib.parse.urlencode(param)
    permintaan = urllib.request.Request(url, headers={"User-Agent": PENGENAL})
    time.sleep(JEDA_API)
    try:
        with urllib.request.urlopen(permintaan, timeout=30) as jawaban:
            return json.loads(jawaban.read().decode("utf-8"))
    except Exception as galat:
        print(f"      ! gagal menghubungi {alamat}: {galat}")
        return None


def unduh_bytes(url):
    permintaan = urllib.request.Request(url, headers={"User-Agent": PENGENAL})
    try:
        with urllib.request.urlopen(permintaan, timeout=60) as jawaban:
            return jawaban.read()
    except Exception:
        return None


def rapikan(teks):
    """Buang tag HTML dan spasi berlebih (nama pemotret dari Commons berupa HTML)."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", teks or ""))).strip()


def nama_sama(a, b):
    def bersih(s):
        return re.sub(r"[^a-z ]", "", s.lower().replace("×", " ")).split()

    return bersih(a) == bersih(b)


# ---------------------------------------------------------------
# Sumber 1: iNaturalist
# ---------------------------------------------------------------
def cari_takson(nama_latin):
    data = ambil_json("https://api.inaturalist.org/v1/taxa", {"q": nama_latin, "per_page": 10})
    if not data or not data.get("results"):
        return None
    for takson in data["results"]:
        if nama_sama(takson.get("name", ""), nama_latin):
            return takson
    return data["results"][0]


def kandidat_inat(id_takson, bagian, jumlah):
    hasil = []
    for anotasi in ANOTASI_INAT[bagian]:
        param = {
            "taxon_id": id_takson,
            "quality_grade": "research",
            "photos": "true",
            "photo_license": "cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa",
            "order_by": "votes",
            "order": "desc",
            "per_page": jumlah * 3,
        }
        if anotasi:
            param["term_id"], param["term_value_id"] = anotasi
        data = ambil_json("https://api.inaturalist.org/v1/observations", param)
        for obs in (data or {}).get("results", []):
            foto = (obs.get("photos") or [None])[0]  # foto pertama = subjek utama pengamatan
            if not foto or not foto.get("url"):
                continue
            ukuran = foto.get("original_dimensions") or {}
            hasil.append(
                {
                    "url": foto["url"].replace("/square.", "/large."),
                    "sumber": "iNaturalist",
                    "pemotret": (obs.get("user") or {}).get("name")
                    or (obs.get("user") or {}).get("login", ""),
                    "lisensi": (foto.get("license_code") or "").upper().replace("CC-", "CC "),
                    "tautan": obs.get("uri")
                    or f"https://www.inaturalist.org/observations/{obs.get('id')}",
                    "lebar": ukuran.get("width", 0),
                    "tinggi": ukuran.get("height", 0),
                }
            )
        if len(hasil) >= jumlah:
            break
    return hasil


# ---------------------------------------------------------------
# Sumber 2: Wikimedia Commons
# ---------------------------------------------------------------
def kandidat_commons(nama_cari, bagian, kata, jumlah):
    data = ambil_json(
        "https://commons.wikimedia.org/w/api.php",
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": f"{nama_cari} {kata} filetype:bitmap",
            "gsrnamespace": 6,
            "gsrlimit": jumlah * 4,
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|size|mime",
            "iiurlwidth": UKURAN_MAKS,
        },
    )
    halaman = sorted(
        ((data or {}).get("query") or {}).get("pages", {}).values(), key=lambda h: h.get("index", 0)
    )
    hasil = []
    for h in halaman:
        info = (h.get("imageinfo") or [{}])[0]
        judul = h.get("title", "").lower()
        if info.get("mime") != "image/jpeg" or KATA_TERLARANG.search(judul):
            continue
        if max(info.get("width", 0), info.get("height", 0)) < UKURAN_MIN:
            continue
        meta = info.get("extmetadata") or {}
        hasil.append(
            {
                "url": info.get("thumburl") or info.get("url"),
                "sumber": "Wikimedia Commons",
                "pemotret": rapikan((meta.get("Artist") or {}).get("value")) or "tidak diketahui",
                "lisensi": rapikan((meta.get("LicenseShortName") or {}).get("value")),
                "tautan": info.get("descriptionurl", ""),
                "lebar": info.get("width", 0),
                "tinggi": info.get("height", 0),
            }
        )
    return hasil


# ---------------------------------------------------------------
# Menyimpan foto
# ---------------------------------------------------------------
def simpan_foto(isi, tujuan):
    """Kecilkan foto ke UKURAN_MAKS lalu simpan sebagai JPG. False jika rusak atau terlalu kecil."""
    if not isi:
        return False
    gambar = cv2.imdecode(np.frombuffer(isi, np.uint8), cv2.IMREAD_COLOR)
    if gambar is None:
        return False
    tinggi, lebar = gambar.shape[:2]
    if max(tinggi, lebar) < UKURAN_MIN:
        return False
    skala = UKURAN_MAKS / max(tinggi, lebar)
    if skala < 1:
        gambar = cv2.resize(
            gambar, (round(lebar * skala), round(tinggi * skala)), interpolation=cv2.INTER_AREA
        )
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    return cv2.imwrite(str(tujuan), gambar, [cv2.IMWRITE_JPEG_QUALITY, 88])


def urutkan(kandidat):
    """Foto mendatar didahulukan karena bingkai website berbentuk 3:2. Urutan lain tetap."""

    def mendatar(k):
        return 0 if not k["lebar"] or k["lebar"] >= k["tinggi"] else 1

    unik, terlihat = [], set()
    for k in kandidat:
        if k["url"] and k["url"] not in terlihat:
            terlihat.add(k["url"])
            unik.append(k)
    return sorted(unik, key=mendatar)


def kumpulkan_bagian(kunci, pohon, takson, bagian, jumlah):
    khusus = CARI_KHUSUS.get(kunci, {})
    kata = khusus.get("kata", {}).get(bagian, KATA_COMMONS[bagian])
    nama_commons = khusus.get("commons", pohon.get("nama_latin", ""))

    kandidat = []
    for sumber in URUTAN_SUMBER[bagian]:
        if sumber == "inat" and takson:
            kandidat += kandidat_inat(takson["id"], bagian, jumlah)
        elif sumber == "commons":
            kandidat += kandidat_commons(nama_commons, bagian, kata, jumlah)
    kandidat = urutkan(kandidat)

    # Hapus kandidat lama bagian ini, lalu unduh bersamaan dan berhenti setelah cukup
    for lama in (FOLDER_PILIHAN / kunci).glob(f"{bagian}_*.jpg"):
        lama.unlink()
    tersimpan = []
    with ThreadPoolExecutor(max_workers=4) as kumpulan:
        isi_semua = list(kumpulan.map(lambda k: unduh_bytes(k["url"]), kandidat[: jumlah * 2]))
    for k, isi in zip(kandidat, isi_semua):
        nomor = len(tersimpan) + 1
        tujuan = FOLDER_PILIHAN / kunci / f"{bagian}_{nomor}.jpg"
        if simpan_foto(isi, tujuan):
            tersimpan.append({**k, "nomor": nomor, "file": f"{kunci}/{bagian}_{nomor}.jpg"})
        if len(tersimpan) >= jumlah:
            break
    return tersimpan


# ---------------------------------------------------------------
# Memilih foto untuk website + kredit
# ---------------------------------------------------------------
def baca_sumber():
    if FILE_SUMBER.exists():
        return json.loads(FILE_SUMBER.read_text(encoding="utf-8"))
    return {}


def simpan_sumber(sumber):
    FOLDER_PILIHAN.mkdir(exist_ok=True)
    FILE_SUMBER.write_text(json.dumps(sumber, ensure_ascii=False, indent=2), encoding="utf-8")


def pakai_foto(sumber, kunci, bagian, nomor):
    """Salin kandidat terpilih ke static/foto/<kunci>_<bagian>.jpg."""
    daftar = sumber.get(kunci, {}).get(bagian, [])
    pilihan = next((k for k in daftar if k["nomor"] == nomor), None)
    if pilihan is None:
        print(f"  Kandidat {kunci} {bagian} nomor {nomor} tidak ada (tersedia: {len(daftar)}).")
        return False
    FOLDER_FOTO.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(FOLDER_PILIHAN / pilihan["file"], FOLDER_FOTO / f"{kunci}_{bagian}.jpg")
    for k in daftar:
        k["dipakai"] = k["nomor"] == nomor
    return True


def tulis_kredit(sumber):
    """Perbarui kredit foto terpilih dan pertahankan sumber foto lain."""
    FOLDER_FOTO.mkdir(parents=True, exist_ok=True)
    kolom = ["file", "pohon", "bagian", "sumber", "pemotret", "lisensi", "tautan"]
    kredit = {}
    if FILE_KREDIT.exists():
        with FILE_KREDIT.open(encoding="utf-8-sig", newline="") as lama:
            kredit = {baris["file"]: baris for baris in csv.DictReader(lama)}
    for kunci, bagian_semua in sumber.items():
        for bagian, daftar in bagian_semua.items():
            for foto in daftar:
                if foto.get("dipakai"):
                    nama = f"{kunci}_{bagian}.jpg"
                    kredit[nama] = {
                        "file": nama,
                        "pohon": kunci,
                        "bagian": bagian,
                        **{k: foto[k] for k in kolom[3:]},
                    }
    with FILE_KREDIT.open("w", newline="", encoding="utf-8") as f:
        tulis = csv.DictWriter(f, fieldnames=kolom)
        tulis.writeheader()
        tulis.writerows(kredit.values())


def tulis_lembar_pilihan(sumber, data):
    """pilihan_foto/index.html: semua kandidat dalam satu halaman, yang dipakai ditandai."""
    bagian_html = []
    for kunci, bagian_semua in sumber.items():
        pohon = data.get(kunci, {})
        baris = []
        for bagian, judul in BAGIAN.items():
            daftar = bagian_semua.get(bagian, [])
            if not daftar:
                baris.append(
                    f"<h3>{judul}</h3><p class='kosong'>Tidak ada foto yang cocok ditemukan.</p>"
                )
                continue
            kartu = "".join(
                f"""
              <figure class="{"dipakai" if k.get("dipakai") else ""}">
                <a href="{html.escape(k["file"])}" target="_blank"><img src="{html.escape(k["file"])}" loading="lazy" alt=""></a>
                <figcaption><b>#{k["nomor"]}</b>{" · dipakai" if k.get("dipakai") else ""}<br>
                  {html.escape(k["sumber"])} · {html.escape(k["pemotret"][:40])} · {html.escape(k["lisensi"])}<br>
                  <code>python tools/unduh_foto_pohon.py --pilih {kunci} {bagian} {k["nomor"]}</code></figcaption>
              </figure>"""
                for k in daftar
            )
            baris.append(f"<h3>{judul}</h3><div class='kisi'>{kartu}</div>")
        bagian_html.append(f"""
          <section id="{kunci}">
            <h2>{html.escape(pohon.get("nama", kunci))} <i>{html.escape(pohon.get("nama_latin", ""))}</i></h2>
            {"".join(baris)}
          </section>""")
    daftar_isi = " · ".join(
        f"<a href='#{k}'>{html.escape(data.get(k, {}).get('nama', k))}</a>" for k in sumber
    )
    halaman = f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><title>Pilihan foto pohon</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem; background: #edf1e8; color: #1d3326; }}
  h2 {{ margin-top: 3rem; border-bottom: 2px solid #2f7a3d; padding-bottom: .3rem; }}
  h3 {{ margin: 1.2rem 0 .5rem; }}
  .kisi {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: .8rem; }}
  figure {{ margin: 0; background: #fbfcf8; border: 2px solid transparent; border-radius: 4px; overflow: hidden; }}
  figure.dipakai {{ border-color: #f0b92b; }}
  img {{ width: 100%; aspect-ratio: 3 / 2; object-fit: cover; display: block; }}
  figcaption {{ padding: .5rem .6rem; font-size: .8rem; line-height: 1.4; }}
  code {{ font-size: .72rem; background: #edf1e8; padding: .1rem .25rem; user-select: all; }}
  .kosong {{ color: #6b5844; }}
</style></head><body>
<h1>Pilihan foto pohon</h1>
<p>Bingkai kuning = foto yang sedang dipakai website. Untuk mengganti, salin perintah di bawah foto
yang kamu suka lalu jalankan di terminal (folder proyek). Klik foto untuk melihat ukuran penuh.</p>
<p>{daftar_isi}</p>
{"".join(bagian_html)}
</body></html>"""
    (FOLDER_PILIHAN / "index.html").write_text(halaman, encoding="utf-8")


# ---------------------------------------------------------------
# Program utama
# ---------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Unduh foto pohon, daun, bunga, dan buah untuk website."
    )
    parser.add_argument("--pohon", nargs="+", help="kunci pohon, contoh: jati nangka (awal: semua)")
    parser.add_argument("--jumlah", type=int, default=6, help="kandidat per bagian (awal: 6)")
    parser.add_argument(
        "--ulang", action="store_true", help="cari ulang walaupun kandidat sudah ada"
    )
    parser.add_argument(
        "--pilih",
        nargs=3,
        metavar=("POHON", "BAGIAN", "NOMOR"),
        help="pakai kandidat tertentu, contoh: --pilih jati daun 3",
    )
    arg = parser.parse_args()

    data = json.loads(FILE_DATA.read_text(encoding="utf-8"))
    sumber = baca_sumber()

    if arg.pilih:
        kunci, bagian, nomor = arg.pilih
        if bagian not in BAGIAN:
            sys.exit(f"Bagian harus salah satu dari: {', '.join(BAGIAN)}")
        if pakai_foto(sumber, kunci, bagian, int(nomor)):
            simpan_sumber(sumber)
            tulis_kredit(sumber)
            tulis_lembar_pilihan(sumber, data)
            print(
                f"Selesai. static/foto/{kunci}_{bagian}.jpg sekarang memakai kandidat nomor {nomor}."
            )
            print("Muat ulang halaman website untuk melihat hasilnya.")
        return

    daftar_kunci = arg.pohon or list(data)
    salah = [k for k in daftar_kunci if k not in data]
    if salah:
        sys.exit(
            f"Kunci tidak ada di data/pohon.json: {', '.join(salah)}\nKunci yang ada: {', '.join(data)}"
        )

    for urutan, kunci in enumerate(daftar_kunci, 1):
        pohon = data[kunci]
        print(
            f"[{urutan}/{len(daftar_kunci)}] {pohon.get('nama', kunci)} ({pohon.get('nama_latin', '-')})"
        )
        takson = cari_takson(pohon.get("nama_latin", "")) if pohon.get("nama_latin") else None
        if takson:
            print(f"      iNaturalist: {takson.get('name')} (id {takson.get('id')})")
        else:
            print("      iNaturalist: takson tidak ditemukan, hanya memakai Wikimedia Commons")

        sumber.setdefault(kunci, {})
        for bagian in BAGIAN:
            sudah = sumber[kunci].get(bagian, [])
            if (
                sudah
                and not arg.ulang
                and all((FOLDER_PILIHAN / k["file"]).exists() for k in sudah)
            ):
                print(
                    f"      {bagian:6} sudah ada {len(sudah)} kandidat (pakai --ulang untuk mencari ulang)"
                )
                continue
            hasil = kumpulkan_bagian(kunci, pohon, takson, bagian, arg.jumlah)
            sumber[kunci][bagian] = hasil
            if hasil:
                pakai_foto(sumber, kunci, bagian, 1)
            print(
                f"      {bagian:6} {len(hasil)} kandidat"
                + ("" if hasil else "  <- tidak ditemukan")
            )
        simpan_sumber(sumber)  # simpan per pohon, aman jika dihentikan di tengah jalan

    tulis_kredit(sumber)
    tulis_lembar_pilihan(sumber, data)
    print("\nSelesai.")
    print(f"  Lihat semua kandidat : {FOLDER_PILIHAN / 'index.html'}")
    print(f"  Foto untuk website   : {FOLDER_FOTO}")
    print(f"  Kredit foto          : {FILE_KREDIT}")


if __name__ == "__main__":
    main()
