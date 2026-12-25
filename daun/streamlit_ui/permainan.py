"""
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

from .kartu import ISTILAH, ikon, nama_istilah, teks_bintang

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
    return (
        "Daun tunggal" if kunci == "tunggal" else "Majemuk " + nama_istilah("jenis", kunci).lower()
    )


# ---------- Menyusun soal ----------
def buat_soal(kunci, data):
    pohon = data[kunci]
    profil = pohon.get("profil_daun", {})
    soal = []

    if profil.get("jenis"):
        soal.append(
            {
                "judul": "Perhatikan daunnya. Termasuk jenis daun apa?",
                "pilihan": [
                    {"teks": nama_jenis(j), "ikon": j, "benar": j == profil["jenis"]}
                    for j in acak(JENIS_DAUN)
                ],
                "penjelasan": ISTILAH["jenis"]["pilihan"][profil["jenis"]][1],
            }
        )

    if profil.get("bentuk") in PENGECOH_BENTUK:
        majemuk = profil.get("jenis", "").startswith("majemuk")
        pengecoh = random.sample(PENGECOH_BENTUK[profil["bentuk"]], 2)
        soal.append(
            {
                "judul": "Bentuk anak daunnya paling mirip yang mana?"
                if majemuk
                else "Bentuk helai daunnya paling mirip yang mana?",
                "pilihan": [
                    {"teks": nama_istilah("bentuk", b), "ikon": b, "benar": b == profil["bentuk"]}
                    for b in acak([profil["bentuk"], *pengecoh])
                ],
                "penjelasan": ISTILAH["bentuk"]["pilihan"][profil["bentuk"]][1],
            }
        )

    # Pengecoh nama pohon diutamakan yang jenis daunnya sama
    lain = acak([k for k in data if k != kunci])
    mirip = [k for k in lain if data[k].get("profil_daun", {}).get("jenis") == profil.get("jenis")]
    pengecoh = (mirip + [k for k in lain if k not in mirip])[:2]
    soal.append(
        {
            "judul": "Dari ciri-cirinya, menurutmu ini pohon apa?",
            "petunjuk": pohon.get("petunjuk") or pohon.get("deskripsi", ""),
            "pilihan": [
                {"teks": data[k]["nama"], "benar": k == kunci} for k in acak([kunci, *pengecoh])
            ],
            "penjelasan": f"Ini {pohon['nama']} ({pohon.get('nama_latin', '')}).",
        }
    )
    return soal


def buat_soal_bonus(kunci, data):
    hasil = []
    for k in data[kunci].get("kuis", [])[:2]:
        pilihan = [
            {"teks": teks, "benar": i == k["jawaban"]} for i, teks in enumerate(k["pilihan"])
        ]
        hasil.append(
            {"judul": k["tanya"], "pilihan": acak(pilihan), "penjelasan": k.get("penjelasan", "")}
        )
    return hasil


# ---------- Album bintang ----------
def album():
    return st.session_state.setdefault("album", {})


def simpan_album(kunci, bintang):
    album()[kunci] = max(album().get(kunci, 0), bintang)  # simpan skor terbaik


# ---------- Alur permainan (dipanggil lewat tombol) ----------
def mulai(kunci, data, id_foto):
    st.session_state.main = {
        "id_foto": id_foto,
        "kunci": kunci,
        "tahap": "soal",
        "nomor": 0,
        "bintang": 0,
        "dijawab": None,
        "lewati": False,
        "daftar": buat_soal(kunci, data),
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
            st.success(
                f"**Kartu pohon terbuka!** Kamu mengumpulkan {main['bintang']} dari {maks} bintang.  "
                f"{teks_bintang(main['bintang'], maks)}"
            )
        bisa_bonus = (
            not main.get("sesudah_bonus") and not main["lewati"] and data[main["kunci"]].get("kuis")
        )
        if bisa_bonus:
            st.button("Soal bonus (+2 bintang)", on_click=_bonus, args=(data,), type="primary")
        return

    soal = main["daftar"][main["nomor"]]
    bonus = main["tahap"] == "bonus"
    langkah = (
        f"Soal bonus {main['nomor'] + 1} dari {len(main['daftar'])}"
        if bonus
        else f"Soal {main['nomor'] + 1} dari {len(main['daftar'])}"
    )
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
            st.button(
                tanda + pilihan["teks"],
                key=f"opsi_{main['tahap']}_{main['nomor']}_{i}",
                on_click=_jawab,
                args=(i,),
                disabled=dijawab is not None,
                width="stretch",
                type="primary" if dijawab is not None and pilihan["benar"] else "secondary",
            )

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
    label = (
        "Soal berikutnya"
        if not terakhir
        else ("Lihat hasil akhir" if bonus else "Buka kartu pohon")
    )
    st.button(label, on_click=_lanjut, type="primary")
