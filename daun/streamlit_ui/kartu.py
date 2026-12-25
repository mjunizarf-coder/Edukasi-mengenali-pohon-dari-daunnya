"""
Tampilan kartu pohon untuk website Streamlit (streamlit_app.py):
ikon daun, kamus istilah, galeri foto, dan detail pohon.
Data dibaca dari data/pohon.json dan foto dari static/foto/ (sama dengan versi laptop).
"""

import base64
import csv
import html
import re

import streamlit as st

from pengaturan import FOLDER_PROYEK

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
            "majemuk_menyirip": (
                "Menyirip",
                "Banyak anak daun tersusun di kiri dan kanan satu ibu tangkai, seperti sirip ikan.",
            ),
            "majemuk_menyirip_ganda": (
                "Menyirip ganda",
                "Ibu tangkai bercabang lagi, dan setiap cabang membawa deretan anak daun kecil.",
            ),
            "majemuk_menjari": (
                "Menjari",
                "Beberapa anak daun keluar dari satu titik di ujung tangkai, seperti jari tangan.",
            ),
        },
    },
    "bentuk": {
        "judul": "Bentuk helai",
        "pilihan": {
            "lanset": (
                "Lanset",
                "Panjang dan sempit, paling lebar di dekat pangkal lalu meruncing ke ujung.",
            ),
            "jorong": ("Jorong", "Lonjong dengan bagian terlebar tepat di tengah daun."),
            "bulat_telur": (
                "Bulat telur",
                "Seperti telur, bagian terlebar berada di dekat pangkal daun.",
            ),
            "bulat_telur_terbalik": (
                "Bulat telur terbalik",
                "Bagian terlebar berada di dekat ujung, lalu menyempit ke arah tangkai.",
            ),
            "berlekuk_dua": (
                "Berlekuk dua",
                "Helai daun terbelah di ujung menjadi dua cuping, seperti sepasang sayap kupu-kupu.",
            ),
            "memanjang": (
                "Memanjang",
                "Panjang dengan kedua sisi hampir sejajar, ujung dan pangkalnya membulat.",
            ),
        },
    },
    "tepi": {
        "judul": "Tepi daun",
        "pilihan": {
            "rata": ("Rata", "Tepi daun mulus tanpa lekukan."),
            "bergerigi": (
                "Bergerigi",
                "Tepi daun bertoreh kecil dan runcing seperti mata gergaji.",
            ),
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
    return (
        f'<img src="data:image/svg+xml;base64,{data}" width="{ukuran * lebar / tinggi:.0f}" '
        f'height="{ukuran}" alt="">'
    )


def teks_bintang(jumlah, maks=5):
    return "★" * jumlah + "☆" * max(0, maks - jumlah)


# ---------- Foto galeri ----------
@st.cache_data
def muat_kredit():
    """Nama pemotret dan lisensi dari static/foto/SUMBER_FOTO.csv (jika ada)."""
    if not FILE_KREDIT.exists():
        return {}
    with open(FILE_KREDIT, encoding="utf-8") as f:
        return {
            b["file"]: f"Foto: {b['pemotret']} ({b['lisensi']}), {b['sumber']}"
            for b in csv.DictReader(f)
        }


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
                st.html(
                    f'<div class="foto-kosong">{ikon_galeri(bagian, pohon)}'
                    f"<p>Foto {judul[bagian].lower()} belum ada.<br>Simpan di static/foto/{html.escape(nama_file)}</p></div>"
                )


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
        judul = (
            "Bentuk anak daun" if kelompok == "bentuk" and majemuk else ISTILAH[kelompok]["judul"]
        )
        potongan.append(
            f'<div class="profil-item">{ikon(kunci, 52)}<div><small>{judul}</small>'
            f"<b>{nama_istilah(kelompok, kunci)}</b><p>{keterangan_istilah(kelompok, kunci)}</p></div></div>"
        )
    return f'<div class="profil">{"".join(potongan)}</div>'


def tampilkan_kartu(kunci, pohon, keyakinan=None):
    """Kartu lengkap satu pohon: galeri, identitas, lalu tab detail."""
    tampilkan_galeri(kunci, pohon)

    famili = pohon.get("klasifikasi", {}).get("famili", "")
    st.markdown(f"*{pohon.get('nama_latin', '')}*")
    st.subheader(pohon.get("nama", kunci), anchor=False)
    keterangan = [
        f"Famili {famili}" if famili else "",
        f"Nama lain: {pohon['nama_lain']}" if pohon.get("nama_lain") else "",
    ]
    if keyakinan is not None:
        keterangan.append(f"Keyakinan model {keyakinan:.0%}")
    st.caption(" · ".join(k for k in keterangan if k))
    if pohon.get("deskripsi"):
        st.write(pohon["deskripsi"])

    tab_daun, tab_pohon, tab_biji, tab_klas, tab_manfaat = st.tabs(
        ["Daun", "Pohon", "Bunga dan biji", "Klasifikasi", "Manfaat"]
    )

    with tab_daun:
        st.html(profil_daun_html(pohon))
        if pohon.get("ciri_daun"):
            st.markdown("**Ciri daun**\n\n" + daftar(pohon["ciri_daun"]))

    with tab_pohon:
        baris = [
            ("Asal", pohon.get("asal")),
            ("Habitat", pohon.get("habitat")),
            ("Tinggi", pohon.get("tinggi")),
            ("Lokasi", pohon.get("lokasi")),
        ]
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
