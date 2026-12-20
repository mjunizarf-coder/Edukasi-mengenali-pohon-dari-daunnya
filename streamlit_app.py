"""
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
