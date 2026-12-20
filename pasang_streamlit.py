"""
PASANG VERSI WEBSITE ONLINE (STREAMLIT) + DATABASE
==================================================
Taruh file ini di folder proyek (sejajar dengan 4_run_website.py), lalu jalankan:

    python pasang_streamlit.py

Yang dilakukan:
  1. Menambahkan file website Streamlit ke folder ini:
       streamlit_app.py, streamlit_kartu.py, streamlit_permainan.py, streamlit_database.py
       packages.txt, .streamlit/config.toml, .streamlit/secrets.toml.example
       docs/deploy-streamlit.md (panduan deploy dan database)
  2. Menambahkan streamlit, sqlalchemy, psycopg2-binary ke requirements.txt
  3. Menambahkan .streamlit/secrets.toml dan data/riwayat.db ke .gitignore
  4. Menambahkan tautan versi online di README.md

AMAN: model/best.pt, dataset/, data/pohon.json, foto, dan kode versi laptop TIDAK diubah.
Tidak perlu training ulang. File yang diubah disalin dulu ke folder cadangan_github/.
"""
import shutil
import sys
from datetime import datetime
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
FOLDER_CADANGAN = FOLDER / "cadangan_github" / datetime.now().strftime("%Y%m%d_%H%M%S")

TAMBAHAN_REQUIREMENTS = ["streamlit>=1.68", "sqlalchemy>=2.0", "psycopg2-binary>=2.9"]
TAMBAHAN_GITIGNORE = [".streamlit/secrets.toml", "data/riwayat.db"]


def cadangkan(path):
    if path.exists():
        tujuan = FOLDER_CADANGAN / path.relative_to(FOLDER)
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, tujuan)


def tulis(path, isi):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(isi, encoding="utf-8")


def tambah_baris(nama_file, baris_baru, judul):
    """Tambahkan baris yang belum ada di akhir file, tanpa mengubah isi lama."""
    file = FOLDER / nama_file
    lama = file.read_text(encoding="utf-8") if file.exists() else ""
    ada = {b.split("#")[0].strip().split(">=")[0].split("==")[0].lower() for b in lama.splitlines()}
    kurang = [b for b in baris_baru if b.split(">=")[0].lower() not in ada]
    if not kurang:
        print(f"  [lewati] {nama_file} sudah lengkap")
        return
    cadangkan(file)
    tulis(file, lama.rstrip("\n") + f"\n\n# {judul}\n" + "\n".join(kurang) + "\n")
    print(f"  [ok] {nama_file}: ditambah {', '.join(kurang)}")


def perbarui_readme():
    file = FOLDER / "README.md"
    if not file.exists():
        return
    teks = file.read_text(encoding="utf-8")
    if "docs/deploy-streamlit.md" in teks:
        print("  [lewati] README.md sudah berisi tautan versi online")
        return
    cadangkan(file)
    sisipan = [
        ("- **Data edukasi terpisah**",
         "- **Versi website online (Streamlit)** yang bisa dibuka lewat link, lengkap dengan papan skor "
         "dan statistik deteksi di database"),
        ("(docs/upload-github.md)",
         "| [Website online (Streamlit) dan database](docs/deploy-streamlit.md) | Menjalankan versi Streamlit, "
         "menyiapkan database Supabase, dan deploy ke Streamlit Community Cloud |"),
        ("├── 4_run_website.py",
         "├── streamlit_app.py        ← versi website online (Streamlit), dibantu streamlit_*.py"),
    ]
    baris = teks.splitlines()
    berhasil = 0
    for penanda, baru in sisipan:
        for i, b in enumerate(baris):
            if penanda in b:
                baris.insert(i + 1, baru)
                berhasil += 1
                break
    teks = "\n".join(baris) + "\n"
    if berhasil < len(sisipan):
        teks += ("\n## Website online (Streamlit)\n\nPanduan menjalankan versi Streamlit dan database ada di "
                 "[docs/deploy-streamlit.md](docs/deploy-streamlit.md).\n")
    tulis(file, teks)
    print("  [ok] README.md: ditambah tautan versi online")


def main():
    if not (FOLDER / "4_run_website.py").exists() or not (FOLDER / "data_pohon.py").exists():
        sys.exit("File ini harus diletakkan di folder proyek (sejajar dengan 4_run_website.py).")

    print("\n=== Memasang versi website online (Streamlit) ===")
    for nama, isi in FILE_BARU.items():
        file = FOLDER / nama
        cadangkan(file)
        tulis(file, isi)
        print(f"  [ok] {nama}")

    tambah_baris("requirements.txt", TAMBAHAN_REQUIREMENTS, "Versi website online (Streamlit) dan database")
    tambah_baris(".gitignore", TAMBAHAN_GITIGNORE, "Database lokal dan rahasia Streamlit")
    perbarui_readme()

    if not (FOLDER / "model" / "best.pt").exists():
        print("  [!] model/best.pt tidak ditemukan. Salin model hasil training ke folder model/.")
    if FOLDER_CADANGAN.exists():
        print(f"  File lama disalin ke {FOLDER_CADANGAN.relative_to(FOLDER)}")

    print("""
Selesai. Langkah berikutnya:
  1. Pasang library baru      : pip install -r requirements.txt
  2. Coba di laptop           : streamlit run streamlit_app.py
  3. Upload ke GitHub         : python upload_github.py --upload
  4. Deploy dan database      : ikuti docs/deploy-streamlit.md
""")


# ===============================================================
# ISI FILE BARU (ditulis ke folder proyek)
# ===============================================================
FILE_BARU = {}

FILE_BARU["streamlit_app.py"] = r'''"""
KENALI POHON DARI DAUNNYA - VERSI WEBSITE ONLINE (STREAMLIT)
============================================================
Versi ini bisa dibuka siapa saja lewat link. Pengunjung memotret daun dengan
kamera HP/laptop atau mengunggah foto, YOLOv8 mengenali pohonnya, lalu website
menampilkan permainan tebak pohon dan kartu pohon.

Jalankan di laptop:      streamlit run streamlit_app.py
Deploy online:           lihat docs/deploy-streamlit.md

Memakai file yang sama dengan versi laptop (4_run_website.py):
    pengaturan.py        CONFIDENCE, lokasi model, nama lokasi
    data_pohon.py        membaca data/pohon.json
    model/best.pt        model hasil training
    static/foto/         foto galeri
Database (riwayat deteksi dan papan skor): streamlit_database.py
"""
import hashlib
import io
import threading

import cv2
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps
from ultralytics import YOLO

import pengaturan as cfg
import streamlit_database as db
import streamlit_permainan as permainan
from data_pohon import buat_kunci, muat_data_pohon
from streamlit_kartu import GAYA, ISTILAH, ikon, tampilkan_kartu, teks_bintang

UKURAN_MAKS = 1280        # foto HP yang besar dikecilkan dulu agar deteksi cepat

st.set_page_config(page_title="Kenali Pohon dari Daunnya", page_icon="🌿", layout="wide")
st.html(GAYA)


# ---------- Model dan data (dimuat sekali, dipakai semua pengunjung) ----------
@st.cache_resource
def muat_model():
    return YOLO(str(cfg.MODEL_DETEKSI)), threading.Lock()


@st.cache_data
def muat_data():
    return muat_data_pohon()


def deteksi(isi_foto):
    """Deteksi daun pada foto. Hasil: kelas dengan keyakinan tertinggi dan dua gambar berkotak."""
    foto = ImageOps.exif_transpose(Image.open(io.BytesIO(isi_foto))).convert("RGB")   # foto HP tidak miring
    foto.thumbnail((UKURAN_MAKS, UKURAN_MAKS))
    gambar = cv2.cvtColor(np.array(foto), cv2.COLOR_RGB2BGR)

    model, kunci_model = muat_model()
    with kunci_model:                       # satu per satu jika banyak pengunjung bersamaan
        hasil = model.predict(gambar, conf=cfg.CONFIDENCE, verbose=False)[0]

    info = {"ada": len(hasil.boxes) > 0}
    if info["ada"]:
        terbaik = int(hasil.boxes.conf.argmax())
        kelas = hasil.names[int(hasil.boxes.cls[terbaik])]
        info.update(kelas=kelas, kunci=buat_kunci(kelas), keyakinan=float(hasil.boxes.conf[terbaik]))
    # Dua versi gambar: dengan nama pohon, dan tanpa nama (untuk permainan agar jawaban tidak bocor)
    info["gambar_label"] = cv2.cvtColor(hasil.plot(), cv2.COLOR_BGR2RGB)
    info["gambar_polos"] = cv2.cvtColor(hasil.plot(labels=False, conf=False), cv2.COLOR_BGR2RGB)
    return info


def formulir_skor(data):
    """Setelah kartu terbuka, pemain bisa menyimpan bintangnya ke papan skor."""
    main = st.session_state.main
    if main["lewati"] or main["bintang"] == 0 or main.get("bintang_tersimpan", -1) >= main["bintang"]:
        if main.get("bintang_tersimpan", -1) >= main["bintang"] > 0:
            st.caption("Skor sudah tersimpan di papan skor.")
        return
    with st.form(f"skor_{main['id_foto']}_{main['bintang']}", border=False):
        nama = st.text_input("Nama untuk papan skor", value=st.session_state.get("nama_pemain", ""),
                             max_chars=40, placeholder="Contoh: Juni")
        if st.form_submit_button("Simpan skor") and nama.strip():
            if db.simpan_skor(nama, main["kunci"], main["bintang"]):
                st.session_state.nama_pemain = nama.strip()
                main["bintang_tersimpan"] = main["bintang"]
                st.rerun()


if not cfg.MODEL_DETEKSI.exists():
    st.error("Model belum ada di model/best.pt. Pastikan file itu ikut diunggah ke GitHub.")
    st.stop()

DATA = muat_data()

st.title("Kenali pohon dari daunnya")
st.caption(f"{cfg.NAMA_LOKASI} · {len(DATA)} jenis pohon · deteksi dengan YOLOv8")

tab_kenali, tab_koleksi, tab_skor, tab_statistik, tab_istilah, tab_tentang = st.tabs(
    ["Kenali daun", "Koleksi pohon", "Papan skor", "Statistik", "Istilah daun", "Tentang"])

# =====================================================================
# Kenali daun
# =====================================================================
with tab_kenali:
    kiri, kanan = st.columns(2)
    with kiri:
        sumber = st.radio("Ambil foto daun dari", ["Kamera", "Unggah foto"], horizontal=True)
    with kanan:
        mode = st.radio("Saat daun dikenali", ["Main tebak-tebakan dulu", "Langsung tampilkan pohonnya"],
                        horizontal=True)
    main_tebak = mode.startswith("Main")

    if sumber == "Kamera":
        foto = st.camera_input("Dekatkan satu helai daun ke kamera, lalu ambil foto")
    else:
        foto = st.file_uploader("Pilih foto daun (di HP bisa langsung memotret)", type=["jpg", "jpeg", "png"])

    if foto is None:
        st.info("Tips: satu helai daun utuh, latar polos, cahaya terang, jarak 20–30 cm.")
    else:
        isi = foto.getvalue()
        id_foto = hashlib.md5(isi).hexdigest()

        # Deteksi dan pencatatan ke database hanya sekali per foto
        if st.session_state.get("id_foto") != id_foto:
            with st.spinner("Mengenali daun..."):
                st.session_state.hasil = deteksi(isi)
            st.session_state.id_foto = id_foto
            st.session_state.pop("main", None)
            hasil_baru = st.session_state.hasil
            if hasil_baru["ada"] and hasil_baru["kunci"] in DATA:
                db.catat_deteksi(hasil_baru["kunci"], hasil_baru["keyakinan"],
                                 "kamera" if sumber == "Kamera" else "unggah")
        hasil = st.session_state.hasil

        if not hasil["ada"]:
            st.image(hasil["gambar_label"], width="stretch")
            st.warning("Daun belum dikenali. Coba satu helai daun utuh dengan latar polos dan cahaya terang, "
                       "lalu ambil foto lagi.")
        elif hasil["kunci"] not in DATA:
            st.image(hasil["gambar_label"], width="stretch")
            st.warning(f"Terdeteksi kelas \"{hasil['kelas']}\", tetapi datanya belum ada di data/pohon.json.")
        else:
            kunci = hasil["kunci"]
            if main_tebak and "main" not in st.session_state:
                permainan.mulai(kunci, DATA, id_foto)
            terbuka = not main_tebak or permainan.kartu_terbuka()

            kolom_foto, kolom_isi = st.columns([1, 1.2], gap="large")
            with kolom_foto:
                st.image(hasil["gambar_label"] if terbuka else hasil["gambar_polos"],
                         caption="Hasil deteksi" if terbuka else "Daun misteri: amati bentuknya untuk menjawab",
                         width="stretch")
            with kolom_isi:
                if main_tebak:
                    permainan.tampilkan(DATA)
                    if permainan.kartu_terbuka():
                        formulir_skor(DATA)
                else:
                    st.success(f"Terdeteksi: **{DATA[kunci]['nama']}** ({hasil['keyakinan']:.0%} yakin)")
                    st.write(DATA[kunci].get("deskripsi", ""))

            if terbuka:
                st.divider()
                tampilkan_kartu(kunci, DATA[kunci], hasil["keyakinan"])

# =====================================================================
# Koleksi pohon (album bintang milik pengunjung ini)
# =====================================================================
with tab_koleksi:
    album = permainan.album()
    ditemukan = [k for k in album if k in DATA]
    st.progress(len(ditemukan) / len(DATA),
                text=f"{len(ditemukan)} dari {len(DATA)} pohon sudah kamu temukan, "
                     f"{sum(album[k] for k in ditemukan)} bintang terkumpul")
    st.caption("Album ini milikmu selama halaman terbuka. Simpan skor ke Papan skor agar tercatat permanen.")

    isi_koleksi = []
    for kunci, pohon in DATA.items():
        profil = pohon.get("profil_daun", {})
        jenis = profil.get("jenis", "")
        nama_ikon = jenis if jenis.startswith("majemuk") else profil.get("bentuk") or "tunggal"
        status = (f'<span class="bintang">{teks_bintang(album[kunci])}</span>' if kunci in album
                  else "<span>belum ditemukan</span>")
        isi_koleksi.append(
            f'<div class="{"ditemukan" if kunci in album else ""}">{ikon(nama_ikon, 40)}'
            f'<p style="margin:0"><b>{pohon["nama"]}</b><i>{pohon.get("nama_latin", "")}</i>{status}</p></div>')
    st.html(f'<div class="koleksi">{"".join(isi_koleksi)}</div>')

    st.divider()
    pilihan = st.selectbox("Baca data pohon", list(DATA), format_func=lambda k: DATA[k]["nama"])
    tampilkan_kartu(pilihan, DATA[pilihan])

# =====================================================================
# Papan skor (dari database, dilihat semua pengunjung)
# =====================================================================
with tab_skor:
    st.subheader("Papan skor", anchor=False)
    peringkat = db.papan_peringkat(db.ambil_skor())
    if peringkat.empty:
        st.info("Belum ada skor. Mainkan tebak pohon, lalu simpan skormu setelah kartu terbuka.")
    else:
        peringkat.insert(0, "Peringkat", range(1, len(peringkat) + 1))
        st.dataframe(peringkat.head(20), hide_index=True, column_config={
            "nama": "Nama",
            "pohon": st.column_config.NumberColumn("Pohon ditemukan", format="%d dari " + str(len(DATA))),
            "bintang": st.column_config.NumberColumn("Total bintang"),
        })
    st.caption(f"Database: {db.nama_database()}")

# =====================================================================
# Statistik deteksi (dari database)
# =====================================================================
with tab_statistik:
    st.subheader("Statistik deteksi", anchor=False)
    riwayat = db.ambil_riwayat()
    if riwayat.empty:
        st.info("Belum ada daun yang dikenali.")
    else:
        riwayat["pohon"] = riwayat["kunci_pohon"].map(lambda k: DATA.get(k, {}).get("nama", k))
        riwayat["waktu"] = pd.to_datetime(riwayat["waktu"]) + pd.Timedelta(hours=7)    # UTC -> WIB
        a, b, c = st.columns(3)
        a.metric("Total daun dikenali", len(riwayat))
        b.metric("Jenis pohon terdeteksi", f"{riwayat['kunci_pohon'].nunique()} dari {len(DATA)}")
        c.metric("Rata-rata keyakinan", f"{riwayat['keyakinan'].mean():.0%}")

        jumlah = riwayat["pohon"].value_counts().rename_axis("Pohon").reset_index(name="Jumlah deteksi")
        st.bar_chart(jumlah, x="Pohon", y="Jumlah deteksi", horizontal=True, sort="-Jumlah deteksi",
                     color="#2f7a3d")

        terbaru = riwayat.head(10)[["waktu", "pohon", "keyakinan", "sumber"]]
        st.markdown("**10 deteksi terakhir**")
        st.dataframe(terbaru, hide_index=True, column_config={
            "waktu": st.column_config.DatetimeColumn("Waktu (WIB)", format="DD/MM/YYYY HH:mm"),
            "pohon": "Pohon",
            "keyakinan": st.column_config.NumberColumn("Keyakinan", format="percent"),
            "sumber": "Sumber foto",
        })
    st.caption(f"Database: {db.nama_database()}. Foto pengunjung tidak disimpan, hanya nama pohon dan waktunya.")

# =====================================================================
# Kamus istilah daun
# =====================================================================
with tab_istilah:
    st.write("Istilah yang dipakai di kartu pohon dan di soal permainan.")
    for kolom, (kelompok, isi) in zip(st.columns(3), ISTILAH.items()):
        with kolom:
            st.markdown(f"**{isi['judul']}**")
            st.html("".join(
                f'<div class="istilah-item">{ikon(kunci, 44)}<div><b>{nama}</b><p>{keterangan}</p></div></div>'
                for kunci, (nama, keterangan) in isi["pilihan"].items()))

# =====================================================================
# Tentang
# =====================================================================
with tab_tentang:
    st.markdown(f"""
**Cara kerja**
1. **Foto daun** diambil dari kamera HP/laptop pengunjung atau diunggah.
2. **YOLOv8** mendeteksi letak daun (kotak) sekaligus mengklasifikasikan jenis pohonnya.
   Hasil dengan keyakinan di bawah {cfg.CONFIDENCE:.0%} diabaikan; jika ada beberapa daun, dipakai yang paling yakin.
3. **Nama kelas** dicocokkan dengan data edukasi di `data/pohon.json`.
4. **Website** menampilkan permainan tebak pohon, kartu pohon, papan skor, dan statistik.

**Data yang disimpan**: nama pohon yang terdeteksi, tingkat keyakinan, waktu, dan nama yang ditulis pemain
di papan skor. Foto pengunjung tidak disimpan.

Proyek edukasi Lab Merdeka Universitas Negeri Surabaya.
""")
'''

FILE_BARU["streamlit_kartu.py"] = r'''"""
Tampilan kartu pohon untuk website Streamlit (streamlit_app.py):
ikon daun, kamus istilah, galeri foto, dan detail pohon.
Data dibaca dari data/pohon.json dan foto dari static/foto/ (sama dengan versi laptop).
"""
import base64
import csv
import html
import re
from pathlib import Path

import streamlit as st

FOLDER_PROYEK = Path(__file__).resolve().parent
FOLDER_FOTO = FOLDER_PROYEK / "static" / "foto"
FILE_IKON = FOLDER_PROYEK / "static" / "ikon-daun.svg"
FILE_KREDIT = FOLDER_FOTO / "SUMBER_FOTO.csv"

HIJAU = "#2f7a3d"
COKELAT = "#6b5844"

# Kamus istilah daun (isinya sama dengan static/istilah.js)
ISTILAH = {
    "jenis": {
        "judul": "Jenis daun",
        "pilihan": {
            "tunggal": ("Tunggal", "Satu tangkai hanya membawa satu helai daun."),
            "majemuk_menyirip": ("Menyirip", "Banyak anak daun tersusun di kiri dan kanan satu ibu tangkai, seperti sirip ikan."),
            "majemuk_menyirip_ganda": ("Menyirip ganda", "Ibu tangkai bercabang lagi, dan setiap cabang membawa deretan anak daun kecil."),
            "majemuk_menjari": ("Menjari", "Beberapa anak daun keluar dari satu titik di ujung tangkai, seperti jari tangan."),
        },
    },
    "bentuk": {
        "judul": "Bentuk helai",
        "pilihan": {
            "lanset": ("Lanset", "Panjang dan sempit, paling lebar di dekat pangkal lalu meruncing ke ujung."),
            "jorong": ("Jorong", "Lonjong dengan bagian terlebar tepat di tengah daun."),
            "bulat_telur": ("Bulat telur", "Seperti telur, bagian terlebar berada di dekat pangkal daun."),
            "bulat_telur_terbalik": ("Bulat telur terbalik", "Bagian terlebar berada di dekat ujung, lalu menyempit ke arah tangkai."),
            "berlekuk_dua": ("Berlekuk dua", "Helai daun terbelah di ujung menjadi dua cuping, seperti sepasang sayap kupu-kupu."),
            "memanjang": ("Memanjang", "Panjang dengan kedua sisi hampir sejajar, ujung dan pangkalnya membulat."),
        },
    },
    "tepi": {
        "judul": "Tepi daun",
        "pilihan": {
            "rata": ("Rata", "Tepi daun mulus tanpa lekukan."),
            "bergerigi": ("Bergerigi", "Tepi daun bertoreh kecil dan runcing seperti mata gergaji."),
            "bergelombang": ("Bergelombang", "Tepi daun naik turun seperti ombak."),
        },
    },
}


def nama_istilah(kelompok, kunci):
    return ISTILAH[kelompok]["pilihan"].get(kunci, ("", ""))[0]


def keterangan_istilah(kelompok, kunci):
    return ISTILAH[kelompok]["pilihan"].get(kunci, ("", ""))[1]


# ---------- Ikon dari static/ikon-daun.svg ----------
@st.cache_data
def _muat_ikon():
    teks = FILE_IKON.read_text(encoding="utf-8")
    pola = r'<symbol id="([^"]+)" viewBox="([^"]+)">(.*?)</symbol>'
    return {nama: (kotak, isi) for nama, kotak, isi in re.findall(pola, teks, re.S)}


def ikon(nama, ukuran=48, warna=HIJAU):
    """Kembalikan satu ikon sebagai tag <img>. Streamlit tidak menampilkan <svg> langsung,
    jadi SVG-nya dibungkus menjadi gambar data URI."""
    kotak, isi = _muat_ikon().get(nama, ("0 0 48 48", ""))
    _, _, lebar, tinggi = (float(x) for x in kotak.split())
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{kotak}" style="color:{warna}">{isi}</svg>'
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (f'<img src="data:image/svg+xml;base64,{data}" width="{ukuran * lebar / tinggi:.0f}" '
            f'height="{ukuran}" alt="">')


def teks_bintang(jumlah, maks=5):
    return "★" * jumlah + "☆" * max(0, maks - jumlah)


# ---------- Foto galeri ----------
@st.cache_data
def muat_kredit():
    """Nama pemotret dan lisensi dari static/foto/SUMBER_FOTO.csv (jika ada)."""
    if not FILE_KREDIT.exists():
        return {}
    with open(FILE_KREDIT, encoding="utf-8") as f:
        return {b["file"]: f"Foto: {b['pemotret']} ({b['lisensi']}), {b['sumber']}" for b in csv.DictReader(f)}


def ikon_galeri(bagian, pohon):
    profil = pohon.get("profil_daun", {})
    if bagian == "pohon":
        return ikon("pohon", 110)
    if bagian in ("bunga", "buah"):
        return ikon(bagian, 90)
    jenis = profil.get("jenis", "")
    return ikon(jenis if jenis.startswith("majemuk") else profil.get("bentuk") or "tunggal", 90)


def tampilkan_galeri(kunci, pohon):
    galeri = pohon.get("galeri") or {}
    judul = {"pohon": "Pohon", "daun": "Daun", "bunga": "Bunga", "buah": "Buah dan biji"}
    for tab, bagian in zip(st.tabs(list(judul.values())), judul):
        with tab:
            nama_file = galeri.get(bagian, f"{kunci}_{bagian}.jpg")
            lokasi = FOLDER_FOTO / nama_file
            if lokasi.exists():
                st.image(str(lokasi), caption=muat_kredit().get(nama_file), width="stretch")
            else:
                st.html(f'<div class="foto-kosong">{ikon_galeri(bagian, pohon)}'
                        f'<p>Foto {judul[bagian].lower()} belum ada.<br>Simpan di static/foto/{html.escape(nama_file)}</p></div>')


# ---------- Kartu pohon ----------
def daftar(isi):
    return "\n".join(f"- {x}" for x in isi)


def profil_daun_html(pohon):
    profil = pohon.get("profil_daun", {})
    majemuk = profil.get("jenis", "").startswith("majemuk")
    potongan = []
    for kelompok in ("jenis", "bentuk", "tepi"):
        kunci = profil.get(kelompok)
        if not kunci:
            continue
        judul = "Bentuk anak daun" if kelompok == "bentuk" and majemuk else ISTILAH[kelompok]["judul"]
        potongan.append(
            f'<div class="profil-item">{ikon(kunci, 52)}<div><small>{judul}</small>'
            f'<b>{nama_istilah(kelompok, kunci)}</b><p>{keterangan_istilah(kelompok, kunci)}</p></div></div>')
    return f'<div class="profil">{"".join(potongan)}</div>'


def tampilkan_kartu(kunci, pohon, keyakinan=None):
    """Kartu lengkap satu pohon: galeri, identitas, lalu tab detail."""
    tampilkan_galeri(kunci, pohon)

    famili = pohon.get("klasifikasi", {}).get("famili", "")
    st.markdown(f"*{pohon.get('nama_latin', '')}*")
    st.subheader(pohon.get("nama", kunci), anchor=False)
    keterangan = [f"Famili {famili}" if famili else "", f"Nama lain: {pohon['nama_lain']}" if pohon.get("nama_lain") else ""]
    if keyakinan is not None:
        keterangan.append(f"Keyakinan model {keyakinan:.0%}")
    st.caption(" · ".join(k for k in keterangan if k))
    if pohon.get("deskripsi"):
        st.write(pohon["deskripsi"])

    tab_daun, tab_pohon, tab_biji, tab_klas, tab_manfaat = st.tabs(
        ["Daun", "Pohon", "Bunga dan biji", "Klasifikasi", "Manfaat"])

    with tab_daun:
        st.html(profil_daun_html(pohon))
        if pohon.get("ciri_daun"):
            st.markdown("**Ciri daun**\n\n" + daftar(pohon["ciri_daun"]))

    with tab_pohon:
        baris = [("Asal", pohon.get("asal")), ("Habitat", pohon.get("habitat")),
                 ("Tinggi", pohon.get("tinggi")), ("Lokasi", pohon.get("lokasi"))]
        st.markdown("\n".join(f"- **{judul}:** {isi}" for judul, isi in baris if isi))
        if pohon.get("ciri_pohon"):
            st.markdown(f"**Ciri pohon**\n\n{pohon['ciri_pohon']}")

    with tab_biji:
        if pohon.get("bunga"):
            st.markdown(f"**Bunga**\n\n{pohon['bunga']}")
        if pohon.get("buah_biji"):
            st.markdown(f"**Buah dan biji**\n\n{pohon['buah_biji']}")
        if pohon.get("perkembangbiakan"):
            st.markdown("**Cara berkembang biak**\n\n" + daftar(pohon["perkembangbiakan"]))

    with tab_klas:
        klas = pohon.get("klasifikasi", {})
        tingkat = ["kingdom", "divisi", "kelas", "ordo", "famili", "genus"]
        isi = [f"| {t.capitalize()} | {klas[t]} |" for t in tingkat if klas.get(t)]
        isi.append(f"| Spesies | *{pohon.get('nama_latin', '')}* |")
        st.markdown("| Tingkat | Nama |\n|---|---|\n" + "\n".join(isi))

    with tab_manfaat:
        if pohon.get("manfaat"):
            st.markdown(daftar(pohon["manfaat"]))
        if pohon.get("fakta_unik"):
            st.info(f"**Tahukah kamu?** {pohon['fakta_unik']}")


# ---------- Gaya tambahan ----------
GAYA = """
<style>
.profil { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: .7rem; margin: .3rem 0 .8rem; }
.profil-item { display: flex; gap: .7rem; align-items: flex-start; background: #fbfcf8;
               border: 1px solid #c9d3c1; border-radius: 6px; padding: .7rem; }
.profil-item img { flex: none; }
.profil-item small { display: block; color: #6b5844; }
.profil-item b { display: block; font-size: 1.05rem; }
.profil-item p { margin: .2rem 0 0; font-size: .9rem; line-height: 1.35; }
.foto-kosong { aspect-ratio: 3 / 2; display: flex; flex-direction: column; align-items: center; justify-content: center;
               gap: .5rem; background: #dfe8d8; border-radius: 6px; color: #6b5844; text-align: center; padding: 1rem; }
.foto-kosong p { margin: 0; font-size: .9rem; }
.ikon-opsi { display: flex; justify-content: center; padding: .4rem 0 .2rem; }
.koleksi { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: .6rem; }
.koleksi div { display: flex; gap: .6rem; align-items: center; background: #fbfcf8; border: 1px solid #c9d3c1;
               border-radius: 6px; padding: .55rem .7rem; }
.koleksi div.ditemukan { border-color: #2f7a3d; }
.koleksi b { display: block; }
.koleksi i, .koleksi span { display: block; font-size: .82rem; color: #6b5844; }
.koleksi span.bintang { color: #b5850b; letter-spacing: .08em; }
.istilah-item { display: flex; gap: .7rem; align-items: flex-start; padding: .5rem 0; border-bottom: 1px solid #c9d3c1; }
.istilah-item p { margin: .15rem 0 0; font-size: .9rem; color: #6b5844; }
</style>
"""
'''

FILE_BARU["streamlit_permainan.py"] = r'''"""
Permainan "Tebak pohon misteri" untuk versi Streamlit.
Aturannya sama dengan static/game.js di versi laptop:
  soal 1  jenis daun   (jawaban dari profil_daun.jenis)
  soal 2  bentuk daun  (jawaban dari profil_daun.bentuk)
  soal 3  tebak pohon  (dari isian petunjuk)
  bonus   2 soal dari isian kuis
Bintang disimpan di st.session_state: milik tiap pengunjung, hilang saat halaman dimuat ulang.
"""
import random

import streamlit as st

from streamlit_kartu import ISTILAH, ikon, nama_istilah, teks_bintang

MAKS_BINTANG = 5
JENIS_DAUN = ["tunggal", "majemuk_menyirip", "majemuk_menjari"]

# Pengecoh bentuk daun dipilih yang mudah dibedakan dari jawabannya
PENGECOH_BENTUK = {
    "jorong": ["lanset", "berlekuk_dua", "memanjang"],
    "bulat_telur": ["lanset", "berlekuk_dua", "memanjang"],
    "bulat_telur_terbalik": ["lanset", "berlekuk_dua", "memanjang"],
    "lanset": ["jorong", "berlekuk_dua", "bulat_telur"],
    "berlekuk_dua": ["lanset", "jorong", "memanjang"],
    "memanjang": ["berlekuk_dua", "bulat_telur", "lanset"],
}


def acak(daftar):
    return random.sample(daftar, len(daftar))


def nama_jenis(kunci):
    return "Daun tunggal" if kunci == "tunggal" else "Majemuk " + nama_istilah("jenis", kunci).lower()


# ---------- Menyusun soal ----------
def buat_soal(kunci, data):
    pohon = data[kunci]
    profil = pohon.get("profil_daun", {})
    soal = []

    if profil.get("jenis"):
        soal.append({
            "judul": "Perhatikan daunnya. Termasuk jenis daun apa?",
            "pilihan": [{"teks": nama_jenis(j), "ikon": j, "benar": j == profil["jenis"]} for j in acak(JENIS_DAUN)],
            "penjelasan": ISTILAH["jenis"]["pilihan"][profil["jenis"]][1],
        })

    if profil.get("bentuk") in PENGECOH_BENTUK:
        majemuk = profil.get("jenis", "").startswith("majemuk")
        pengecoh = random.sample(PENGECOH_BENTUK[profil["bentuk"]], 2)
        soal.append({
            "judul": "Bentuk anak daunnya paling mirip yang mana?" if majemuk
                     else "Bentuk helai daunnya paling mirip yang mana?",
            "pilihan": [{"teks": nama_istilah("bentuk", b), "ikon": b, "benar": b == profil["bentuk"]}
                        for b in acak([profil["bentuk"], *pengecoh])],
            "penjelasan": ISTILAH["bentuk"]["pilihan"][profil["bentuk"]][1],
        })

    # Pengecoh nama pohon diutamakan yang jenis daunnya sama
    lain = acak([k for k in data if k != kunci])
    mirip = [k for k in lain if data[k].get("profil_daun", {}).get("jenis") == profil.get("jenis")]
    pengecoh = (mirip + [k for k in lain if k not in mirip])[:2]
    soal.append({
        "judul": "Dari ciri-cirinya, menurutmu ini pohon apa?",
        "petunjuk": pohon.get("petunjuk") or pohon.get("deskripsi", ""),
        "pilihan": [{"teks": data[k]["nama"], "benar": k == kunci} for k in acak([kunci, *pengecoh])],
        "penjelasan": f"Ini {pohon['nama']} ({pohon.get('nama_latin', '')}).",
    })
    return soal


def buat_soal_bonus(kunci, data):
    hasil = []
    for k in data[kunci].get("kuis", [])[:2]:
        pilihan = [{"teks": teks, "benar": i == k["jawaban"]} for i, teks in enumerate(k["pilihan"])]
        hasil.append({"judul": k["tanya"], "pilihan": acak(pilihan), "penjelasan": k.get("penjelasan", "")})
    return hasil


# ---------- Album bintang ----------
def album():
    return st.session_state.setdefault("album", {})


def simpan_album(kunci, bintang):
    album()[kunci] = max(album().get(kunci, 0), bintang)    # simpan skor terbaik


# ---------- Alur permainan (dipanggil lewat tombol) ----------
def mulai(kunci, data, id_foto):
    st.session_state.main = {
        "id_foto": id_foto, "kunci": kunci, "tahap": "soal", "nomor": 0,
        "bintang": 0, "dijawab": None, "lewati": False, "daftar": buat_soal(kunci, data),
    }


def _jawab(indeks):
    main = st.session_state.main
    main["dijawab"] = indeks
    if main["daftar"][main["nomor"]]["pilihan"][indeks]["benar"]:
        main["bintang"] += 1


def _lanjut():
    main = st.session_state.main
    main["dijawab"] = None
    if main["nomor"] < len(main["daftar"]) - 1:
        main["nomor"] += 1
    else:
        main["sesudah_bonus"] = main["tahap"] == "bonus"
        main["tahap"] = "hasil"
        simpan_album(main["kunci"], main["bintang"])


def _lewati():
    main = st.session_state.main
    main.update(lewati=True, tahap="hasil", dijawab=None)
    simpan_album(main["kunci"], main["bintang"])


def _bonus(data):
    main = st.session_state.main
    main.update(tahap="bonus", nomor=0, dijawab=None, daftar=buat_soal_bonus(main["kunci"], data))


def kartu_terbuka():
    main = st.session_state.get("main")
    return bool(main) and main["tahap"] == "hasil"


def tampilkan(data):
    """Gambar soal yang sedang berjalan, atau ringkasan skor setelah kartu terbuka."""
    main = st.session_state.main

    if main["tahap"] == "hasil":
        maks = MAKS_BINTANG if main.get("sesudah_bonus") or main["lewati"] else 3
        if main["lewati"]:
            st.info("Kamu melewati soalnya. Coba lagi lain kali untuk mengumpulkan bintang.")
        else:
            st.success(f"**Kartu pohon terbuka!** Kamu mengumpulkan {main['bintang']} dari {maks} bintang.  "
                       f"{teks_bintang(main['bintang'], maks)}")
        bisa_bonus = not main.get("sesudah_bonus") and not main["lewati"] and data[main["kunci"]].get("kuis")
        if bisa_bonus:
            st.button("Soal bonus (+2 bintang)", on_click=_bonus, args=(data,), type="primary")
        return

    soal = main["daftar"][main["nomor"]]
    bonus = main["tahap"] == "bonus"
    langkah = f"Soal bonus {main['nomor'] + 1} dari {len(main['daftar'])}" if bonus \
        else f"Soal {main['nomor'] + 1} dari {len(main['daftar'])}"
    st.markdown(f"**{langkah}** &nbsp; :orange[{teks_bintang(main['bintang'])}]")
    st.markdown(f"#### {soal['judul']}")
    if soal.get("petunjuk"):
        st.info(f"Petunjuk: “{soal['petunjuk']}”")

    dijawab = main["dijawab"]
    for i, (kolom, pilihan) in enumerate(zip(st.columns(len(soal["pilihan"])), soal["pilihan"])):
        with kolom:
            if pilihan.get("ikon"):
                st.html(f'<div class="ikon-opsi">{ikon(pilihan["ikon"], 64)}</div>')
            tanda = ""
            if dijawab is not None and pilihan["benar"]:
                tanda = "✓ "
            elif dijawab == i:
                tanda = "✗ "
            st.button(tanda + pilihan["teks"], key=f"opsi_{main['tahap']}_{main['nomor']}_{i}",
                      on_click=_jawab, args=(i,), disabled=dijawab is not None, width="stretch",
                      type="primary" if dijawab is not None and pilihan["benar"] else "secondary")

    if dijawab is None:
        if not bonus:
            st.button("Lewati, langsung lihat jawabannya", on_click=_lewati, type="tertiary")
        return

    benar_teks = next(p["teks"] for p in soal["pilihan"] if p["benar"])
    if soal["pilihan"][dijawab]["benar"]:
        st.success(f"**Benar!** {soal['penjelasan']}")
    else:
        st.error(f"**Belum tepat.** Jawabannya {benar_teks}. {soal['penjelasan']}")
    terakhir = main["nomor"] == len(main["daftar"]) - 1
    label = "Soal berikutnya" if not terakhir else ("Lihat hasil akhir" if bonus else "Buka kartu pohon")
    st.button(label, on_click=_lanjut, type="primary")
'''

FILE_BARU["streamlit_database.py"] = r'''"""
DATABASE WEBSITE STREAMLIT
==========================
Menyimpan data yang terus bertambah saat website dipakai:

  riwayat_deteksi : setiap daun yang dikenali (waktu, pohon, keyakinan, sumber foto).
                    Foto pengunjung TIDAK disimpan.
  papan_skor      : skor permainan yang disimpan pemain (nama, pohon, bintang).

Database yang dipakai dipilih otomatis:
  - Ada pengaturan [connections.database] di Secrets  -> PostgreSQL online (Supabase), data permanen
  - Tidak ada pengaturan (misalnya di laptop)         -> SQLite, file data/riwayat.db

Data pohon (data/pohon.json), foto, dan model tetap dibaca dari file di repository,
bukan dari database ini.
"""
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st
from sqlalchemy import Column, DateTime, Float, Integer, MetaData, String, Table, select

FILE_SQLITE = Path(__file__).resolve().parent / "data" / "riwayat.db"

# ---------- Struktur tabel (dibuat otomatis jika belum ada) ----------
metadata = MetaData()

RIWAYAT = Table(
    "riwayat_deteksi", metadata,
    Column("id", Integer, primary_key=True),
    Column("waktu", DateTime, nullable=False),
    Column("kunci_pohon", String(50), nullable=False),
    Column("keyakinan", Float),
    Column("sumber", String(20)),          # "kamera" atau "unggah"
)

SKOR = Table(
    "papan_skor", metadata,
    Column("id", Integer, primary_key=True),
    Column("waktu", DateTime, nullable=False),
    Column("nama", String(40), nullable=False),
    Column("kunci_pohon", String(50), nullable=False),
    Column("bintang", Integer, nullable=False),
)


def database_online():
    """True jika alamat database online sudah diisi di Secrets."""
    try:
        return "database" in st.secrets.get("connections", {})
    except Exception:            # belum ada file secrets sama sekali
        return False


@st.cache_resource
def koneksi():
    """Sambungan database, dibuat sekali untuk semua pengunjung."""
    if database_online():
        conn = st.connection("database", type="sql", pool_pre_ping=True)
    else:
        FILE_SQLITE.parent.mkdir(exist_ok=True)
        conn = st.connection("database", type="sql", url=f"sqlite:///{FILE_SQLITE}")
    metadata.create_all(conn.engine)        # buat tabel jika belum ada
    return conn


def nama_database():
    return "PostgreSQL online (Supabase)" if database_online() else "SQLite lokal (data/riwayat.db)"


def _sekarang():
    return datetime.now(timezone.utc).replace(tzinfo=None)     # disimpan dalam UTC


def _simpan(tabel, **isi):
    """Tambah satu baris. Jika database bermasalah, website tetap berjalan."""
    try:
        with koneksi().session as sesi:
            sesi.execute(tabel.insert().values(waktu=_sekarang(), **isi))
            sesi.commit()
        return True
    except Exception as galat:
        st.toast(f"Data tidak tersimpan ke database: {type(galat).__name__}")
        return False


def _baca(perintah):
    try:
        with koneksi().session as sesi:
            return pd.DataFrame(sesi.execute(perintah).mappings().all())
    except Exception as galat:
        st.warning(f"Database belum bisa dibaca: {type(galat).__name__}. Periksa pengaturan Secrets.")
        return pd.DataFrame()


# ---------- Dipakai oleh streamlit_app.py ----------
def catat_deteksi(kunci_pohon, keyakinan, sumber):
    return _simpan(RIWAYAT, kunci_pohon=kunci_pohon, keyakinan=round(float(keyakinan), 4), sumber=sumber)


def simpan_skor(nama, kunci_pohon, bintang):
    return _simpan(SKOR, nama=nama.strip()[:40], kunci_pohon=kunci_pohon, bintang=int(bintang))


def ambil_riwayat():
    return _baca(select(RIWAYAT.c.waktu, RIWAYAT.c.kunci_pohon, RIWAYAT.c.keyakinan, RIWAYAT.c.sumber)
                 .order_by(RIWAYAT.c.waktu.desc()))


def ambil_skor():
    return _baca(select(SKOR.c.nama, SKOR.c.kunci_pohon, SKOR.c.bintang, SKOR.c.waktu))


def papan_peringkat(skor):
    """Satu baris per pemain: jumlah pohon ditemukan dan total bintang (skor terbaik tiap pohon)."""
    if skor.empty:
        return skor
    terbaik = skor.groupby(["nama", "kunci_pohon"], as_index=False)["bintang"].max()
    hasil = terbaik.groupby("nama").agg(pohon=("kunci_pohon", "nunique"), bintang=("bintang", "sum"))
    return hasil.sort_values(["bintang", "pohon"], ascending=False).reset_index()
'''

FILE_BARU["packages.txt"] = r'''libgl1
'''

FILE_BARU[".streamlit/config.toml"] = r'''# Tampilan website Streamlit (warna sama dengan versi laptop)
[theme]
primaryColor = "#2f7a3d"
backgroundColor = "#edf1e8"
secondaryBackgroundColor = "#fbfcf8"
textColor = "#1d3326"

[server]
maxUploadSize = 10      # batas ukuran foto unggahan (MB)

[browser]
gatherUsageStats = false
'''

FILE_BARU[".streamlit/secrets.toml.example"] = r'''# Alamat database online (Supabase). Isi ini ditempel di Streamlit Cloud:
#   halaman aplikasi > Manage app > Settings > Secrets
# Untuk mencoba di laptop, salin file ini menjadi .streamlit/secrets.toml
# (file itu tidak ikut diunggah ke GitHub). Tanpa file ini, website memakai SQLite lokal.
#
# Ambil alamatnya di Supabase: tombol Connect > Session pooler, lalu ganti [YOUR-PASSWORD].

[connections.database]
url = "postgresql://postgres.PROJECT_REF:PASSWORD_DATABASE@aws-0-REGION.pooler.supabase.com:5432/postgres"
'''

FILE_BARU["docs/deploy-streamlit.md"] = r'''# Website online (Streamlit) dan database

[← Kembali ke README](../README.md)

Versi Streamlit membuat website bisa dibuka siapa saja lewat link, tanpa laptop menyala. Pengunjung memotret daun dengan kamera HP/laptop mereka sendiri.

| | Versi laptop (`4_run_website.py`) | Versi online (`streamlit_app.py`) |
|---|---|---|
| Dibuka dari | Laptop yang menjalankan program | Link, dari HP atau laptop mana saja |
| Kamera | Video live dari webcam laptop | Ambil foto dari kamera pengunjung, atau unggah foto |
| Data pohon, foto, model | File di folder proyek | File yang sama, diambil dari GitHub |
| Database | Tidak ada | Riwayat deteksi dan papan skor |

## File yang dipakai

| File | Isi |
|---|---|
| `streamlit_app.py` | Halaman utama: deteksi, permainan, koleksi, papan skor, statistik |
| `streamlit_kartu.py` | Tampilan kartu pohon, galeri, ikon, kamus istilah |
| `streamlit_permainan.py` | Soal tebak pohon dan album bintang |
| `streamlit_database.py` | Penyimpanan riwayat deteksi dan papan skor |
| `packages.txt` | Library sistem untuk OpenCV di server Streamlit |
| `.streamlit/config.toml` | Warna tema dan batas ukuran unggahan |
| `.streamlit/secrets.toml.example` | Contoh pengaturan alamat database online |

File lama tetap dipakai: `pengaturan.py`, `data_pohon.py`, `data/pohon.json`, `model/best.pt`, dan `static/`.

## Cara kerja database

Data dibagi menjadi dua jenis:

| Data | Disimpan di | Cara mengubah |
|---|---|---|
| Data pohon, foto galeri, model | File di GitHub (`data/pohon.json`, `static/foto/`, `model/best.pt`) | Edit file di laptop, lalu `python upload_github.py --upload` |
| Riwayat deteksi dan papan skor | Database (tabel `riwayat_deteksi` dan `papan_skor`) | Bertambah otomatis saat website dipakai |

Database dipilih otomatis oleh `streamlit_database.py`:
- **Ada pengaturan `[connections.database]` di Secrets** → PostgreSQL online (Supabase). Data permanen.
- **Tidak ada pengaturan** → SQLite, file `data/riwayat.db`. Cocok untuk mencoba di laptop. Di Streamlit Cloud, data SQLite **hilang** setiap aplikasi dimulai ulang, jadi untuk website online gunakan Supabase.

Tabel dibuat otomatis saat website pertama kali dibuka. **Foto pengunjung tidak disimpan**, hanya nama pohon, tingkat keyakinan, sumber foto, waktu, dan nama yang ditulis pemain di papan skor.

---

## Langkah 1. Coba di laptop

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Browser terbuka di **http://localhost:8501**. Database yang dipakai adalah SQLite (`data/riwayat.db`).

## Langkah 2. Upload ke GitHub

```bash
python upload_github.py --upload
```

Pastikan `model/best.pt` ikut terunggah.

## Langkah 3. Siapkan database online (Supabase, gratis)

1. Daftar di https://supabase.com (bisa login dengan akun GitHub).
2. **New project**:
   - Name: `kenali-pohon`
   - Database Password: buat password **hanya huruf dan angka** (tanpa `@`, `#`, `/`, `:`), lalu catat
   - Region: **Southeast Asia (Singapore)** agar dekat dengan Indonesia
3. Tunggu sampai project siap, lalu klik tombol **Connect** di bagian atas.
4. Pilih **Session pooler** (bukan Direct connection), lalu salin alamatnya. Bentuknya:
   ```
   postgresql://postgres.xxxxxxxx:[YOUR-PASSWORD]@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres
   ```
5. Ganti `[YOUR-PASSWORD]` dengan password dari langkah 2 (tanpa tanda kurung siku).

> Harus memakai **Session pooler**. Alamat Direct connection Supabase memakai IPv6 yang tidak bisa dijangkau dari Streamlit Cloud.

Mencoba database online dari laptop (opsional): salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, isi alamatnya, lalu jalankan ulang `streamlit run streamlit_app.py`. File `secrets.toml` tidak ikut diunggah ke GitHub.

## Langkah 4. Deploy di Streamlit Community Cloud (gratis)

1. Buka https://share.streamlit.io dan login dengan akun GitHub.
2. Klik **Create app** → **Deploy a public app from GitHub**.
3. Isi:
   - Repository: `mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya`
   - Branch: `main`
   - Main file path: `streamlit_app.py`
   - App URL: misalnya `kenali-pohon-unesa` (menjadi `kenali-pohon-unesa.streamlit.app`)
4. Klik **Advanced settings**:
   - Python version: **3.11**
   - Secrets: tempel
     ```toml
     [connections.database]
     url = "postgresql://postgres.xxxxxxxx:PASSWORDMU@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres"
     ```
5. Klik **Deploy**. Proses pertama bisa memakan waktu 5–15 menit karena memasang PyTorch.
6. Setelah selesai, buka tab **Statistik** atau **Papan skor**. Di bagian bawah harus tertulis **Database: PostgreSQL online (Supabase)**.

Bagikan link `https://kenali-pohon-unesa.streamlit.app` ke siapa saja.

## Memperbarui website

Ubah file di laptop (misalnya `data/pohon.json` atau foto), lalu:
```bash
python upload_github.py --upload
```
Streamlit Cloud mengambil perubahan dari GitHub secara otomatis. Jika belum berubah, buka aplikasi lalu pilih **Manage app › Reboot app**.

Untuk mengubah alamat database: **Manage app › Settings › Secrets**.

---

## Hal yang perlu diketahui

- **Aplikasi tidur** jika lama tidak dikunjungi. Pengunjung pertama cukup menekan tombol untuk membangunkannya, lalu menunggu sebentar. Buka link beberapa menit sebelum presentasi.
- **Project Supabase gratis dijeda** jika tidak ada aktivitas selama sekitar seminggu. Data tidak hilang: buka dashboard Supabase lalu klik **Resume project**.
- **Kamera** membutuhkan izin browser. Saat diminta, pilih **Izinkan**.
- Server Streamlit gratis hanya memakai CPU dan memori terbatas. Deteksi dilakukan satu per satu, jadi jika banyak pengunjung bersamaan, hasil bisa sedikit tertunda.

## Masalah umum

**`ImportError: libGL.so.1`**
Pastikan file `packages.txt` (isi: `libgl1`) ada di folder utama repository dan sudah terunggah.

**`ModuleNotFoundError`**
Pastikan `requirements.txt` berisi `streamlit`, `sqlalchemy`, dan `psycopg2-binary`, lalu upload ulang. Pastikan Python version 3.11.

**Tulisan "Database belum bisa dibaca" atau "Data tidak tersimpan ke database"**
- Periksa alamat di Secrets: harus **Session pooler** (host berakhiran `pooler.supabase.com`), dan `[YOUR-PASSWORD]` sudah diganti password yang benar.
- Jika password mengandung simbol, ganti password database di Supabase (**Project Settings › Database › Reset database password**) dengan huruf dan angka saja.
- Periksa apakah project Supabase sedang dijeda.

**"This app has gone over its resource limits"**
Buka **Manage app › Reboot app**. Jika sering terjadi, pastikan model yang dipakai `yolov8n` (nano).

**Pemasangan library terlalu lama atau gagal karena ukuran**
Tambahkan baris berikut di bagian **atas** `requirements.txt` agar PyTorch versi CPU (lebih kecil) yang dipasang, lalu upload ulang:
```
--extra-index-url https://download.pytorch.org/whl/cpu
torch
torchvision
```
'''


if __name__ == "__main__":
    main()
