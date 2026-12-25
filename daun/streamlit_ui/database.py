"""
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

import pandas as pd
import streamlit as st
from sqlalchemy import Column, DateTime, Float, Integer, MetaData, String, Table, select

from pengaturan import FOLDER_PROYEK

FILE_SQLITE = FOLDER_PROYEK / "data" / "riwayat.db"

# ---------- Struktur tabel (dibuat otomatis jika belum ada) ----------
metadata = MetaData()

RIWAYAT = Table(
    "riwayat_deteksi",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("waktu", DateTime, nullable=False),
    Column("kunci_pohon", String(50), nullable=False),
    Column("keyakinan", Float),
    Column("sumber", String(20)),  # "kamera" atau "unggah"
)

SKOR = Table(
    "papan_skor",
    metadata,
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
    except Exception:  # belum ada file secrets sama sekali
        return False


@st.cache_resource
def koneksi():
    """Sambungan database, dibuat sekali untuk semua pengunjung."""
    if database_online():
        conn = st.connection("database", type="sql", pool_pre_ping=True)
    else:
        FILE_SQLITE.parent.mkdir(exist_ok=True)
        conn = st.connection("database", type="sql", url=f"sqlite:///{FILE_SQLITE}")
    metadata.create_all(conn.engine)  # buat tabel jika belum ada
    return conn


def nama_database():
    return "PostgreSQL online (Supabase)" if database_online() else "SQLite lokal (data/riwayat.db)"


def _sekarang():
    return datetime.now(timezone.utc).replace(tzinfo=None)  # disimpan dalam UTC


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
        st.warning(
            f"Database belum bisa dibaca: {type(galat).__name__}. Periksa pengaturan Secrets."
        )
        return pd.DataFrame()


# ---------- Dipakai oleh streamlit_app.py ----------
def catat_deteksi(kunci_pohon, keyakinan, sumber):
    return _simpan(
        RIWAYAT, kunci_pohon=kunci_pohon, keyakinan=round(float(keyakinan), 4), sumber=sumber
    )


def simpan_skor(nama, kunci_pohon, bintang):
    return _simpan(SKOR, nama=nama.strip()[:40], kunci_pohon=kunci_pohon, bintang=int(bintang))


def ambil_riwayat():
    return _baca(
        select(
            RIWAYAT.c.waktu, RIWAYAT.c.kunci_pohon, RIWAYAT.c.keyakinan, RIWAYAT.c.sumber
        ).order_by(RIWAYAT.c.waktu.desc())
    )


def ambil_skor():
    return _baca(select(SKOR.c.nama, SKOR.c.kunci_pohon, SKOR.c.bintang, SKOR.c.waktu))


def papan_peringkat(skor):
    """Satu baris per pemain: jumlah pohon ditemukan dan total bintang (skor terbaik tiap pohon)."""
    if skor.empty:
        return skor
    terbaik = skor.groupby(["nama", "kunci_pohon"], as_index=False)["bintang"].max()
    hasil = terbaik.groupby("nama").agg(
        pohon=("kunci_pohon", "nunique"), bintang=("bintang", "sum")
    )
    return hasil.sort_values(["bintang", "pohon"], ascending=False).reset_index()
