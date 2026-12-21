"""
UPLOAD PROYEK KE GITHUB
=======================
Taruh file ini di folder proyek (sejajar dengan 4_run_website.py), lalu jalankan:

    python upload_github.py

Saat pertama kali dijalankan, skrip ini:
  1. Memindahkan API key Roboflow dari pengaturan.py ke file .env (file .env tidak ikut diunggah)
  2. Membuat dokumentasi: README.md dan folder docs/
  3. Membuat .gitignore, .gitattributes, .env.example, dan LICENSE
  4. Mengunggah proyek ke GitHub

Jalankan lagi kapan saja untuk mengunggah perubahan terbaru.

AMAN: model/best.pt, dataset/, hasil_training/, data/pohon.json, dan foto TIDAK diubah atau dihapus.
File yang diubah (pengaturan.py, 1_download_data.py, README.md lama) disalin dulu ke folder cadangan_github/.

Pilihan:
    python upload_github.py --siapkan    hanya menyiapkan file, belum upload
    python upload_github.py --upload     hanya upload (lewati persiapan)
"""
import argparse
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
NAMA_PEMBUAT = "Mukhammad Junizar Firmansyah"     # dipakai di LICENSE, boleh diganti
REPO_GITHUB = "https://github.com/mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya.git"
BATAS_GITHUB_MB = 95                              # GitHub menolak file di atas 100 MB
FOLDER_CADANGAN = FOLDER / "cadangan_github" / datetime.now().strftime("%Y%m%d_%H%M%S")


# ---------------------------------------------------------------
# Bantuan kecil
# ---------------------------------------------------------------
def cadangkan(path):
    """Salin file ke folder cadangan sebelum diubah."""
    if path.exists():
        tujuan = FOLDER_CADANGAN / path.relative_to(FOLDER)
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, tujuan)


def tulis(path, isi):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(isi, encoding="utf-8")


def tanya_ya(pertanyaan):
    return input(f"{pertanyaan} (y/n): ").strip().lower() in ("y", "ya", "yes")


# ---------------------------------------------------------------
# 1. Pindahkan API key ke .env
# ---------------------------------------------------------------
FUNGSI_RAHASIA = '''

def baca_rahasia(nama):
    """Baca nilai rahasia dari environment variable atau file .env.
    File .env tidak ikut diunggah ke GitHub (lihat .gitignore), jadi API key tetap aman."""
    if os.environ.get(nama):
        return os.environ[nama]
    file_env = FOLDER_PROYEK / ".env"
    if file_env.exists():
        for baris in file_env.read_text(encoding="utf-8").splitlines():
            kunci, _, nilai = baris.partition("=")
            if kunci.strip() == nama:
                return nilai.strip().strip('"').strip("'")
    return ""
'''


def siapkan_pengaturan():
    file = FOLDER / "pengaturan.py"
    teks = file.read_text(encoding="utf-8")
    if "def baca_rahasia" in teks:
        print("  [lewati] pengaturan.py sudah membaca API key dari .env")
        return

    cocok = re.search(r'^ROBOFLOW_API_KEY\s*=\s*["\']([^"\']*)["\'].*$', teks, re.M)
    baris_folder = re.search(r"^FOLDER_PROYEK\s*=.*$", teks, re.M)
    if not cocok or not baris_folder:
        print("  [!] Format pengaturan.py berbeda, API key tidak dipindahkan. Periksa manual sebelum upload.")
        return
    api_key = cocok.group(1)

    cadangkan(file)
    baru = teks.replace(cocok.group(0),
                        '# API key ditulis di file .env (salin dari .env.example), bukan di sini\n'
                        'ROBOFLOW_API_KEY = baca_rahasia("ROBOFLOW_API_KEY")')
    baru = baru.replace(baris_folder.group(0), baris_folder.group(0) + FUNGSI_RAHASIA, 1)
    if not re.search(r"^import os$", baru, re.M):
        baru = re.sub(r"^from pathlib import Path$", "import os\nfrom pathlib import Path", baru, count=1, flags=re.M)
    tulis(file, baru)

    file_env = FOLDER / ".env"
    if not file_env.exists():
        tulis(file_env, "# API key Roboflow (file ini TIDAK ikut diunggah ke GitHub)\n"
                        f"ROBOFLOW_API_KEY={api_key}\n")

    # Pastikan pengaturan.py masih bisa dibaca dan API key terbaca dari .env
    uji = subprocess.run([sys.executable, "-c", "import pengaturan as c; print(c.ROBOFLOW_API_KEY)"],
                         cwd=FOLDER, capture_output=True, text=True)
    if uji.returncode != 0 or uji.stdout.strip() != api_key:
        shutil.copy2(FOLDER_CADANGAN / "pengaturan.py", file)
        print("  [!] Gagal memindahkan API key, pengaturan.py dikembalikan seperti semula.")
        print("     ", uji.stderr.strip()[-300:])
        return
    print("  [ok] API key dipindah dari pengaturan.py ke .env")


def siapkan_download():
    file = FOLDER / "1_download_data.py"
    if not file.exists():
        return
    teks = file.read_text(encoding="utf-8")
    lama = "    rf = Roboflow(api_key=cfg.ROBOFLOW_API_KEY)"
    if "API key Roboflow belum diisi" in teks or lama not in teks:
        return
    cadangkan(file)
    pesan = ('    if not cfg.ROBOFLOW_API_KEY:\n'
             '        raise SystemExit(\n'
             '            "API key Roboflow belum diisi.\\n"\n'
             '            "Salin file .env.example menjadi .env, lalu isi ROBOFLOW_API_KEY=api_key_kamu\\n"\n'
             '            "API key ada di Roboflow: Settings > API Keys.")\n\n')
    tulis(file, teks.replace(lama, pesan + lama, 1))
    print("  [ok] 1_download_data.py memberi pesan jelas jika API key kosong")


# ---------------------------------------------------------------
# 2. File pendukung repository dan dokumentasi
# ---------------------------------------------------------------
def siapkan_gitignore():
    file = FOLDER / ".gitignore"
    ada = file.read_text(encoding="utf-8").splitlines() if file.exists() else []
    kurang = [b for b in GITIGNORE.splitlines() if b.strip() and not b.startswith("#") and b not in ada]
    if not file.exists():
        tulis(file, GITIGNORE)
        print("  [ok] .gitignore dibuat")
    elif kurang:
        tulis(file, "\n".join(ada) + "\n\n# Ditambahkan oleh upload_github.py\n" + "\n".join(kurang) + "\n")
        print(f"  [ok] .gitignore dilengkapi ({len(kurang)} baris)")


def tampilan_readme():
    """Bagian tangkapan layar di README, hanya untuk gambar yang benar-benar ada."""
    gambar = []
    for nama, judul in [("permainan", "Permainan tebak pohon"), ("kartu", "Kartu pohon"), ("koleksi", "Koleksi pohon")]:
        for ekstensi in ("jpg", "png"):
            if (FOLDER / "docs" / "gambar" / f"{nama}.{ekstensi}").exists():
                gambar.append(f"![{judul}](docs/gambar/{nama}.{ekstensi})")
                break
    if gambar:
        return "## Tampilan\n\n" + "\n\n".join(gambar) + "\n"
    return ("<!-- Tangkapan layar: simpan di docs/gambar/ dengan nama permainan.jpg, kartu.jpg, koleksi.jpg,\n"
            "     lalu tulis di sini, contoh: ![Permainan tebak pohon](docs/gambar/permainan.jpg) -->\n")


def siapkan_dokumen():
    for nama, isi in DOKUMEN.items():
        file = FOLDER / nama
        if nama == "README.md":
            # README lama (tanpa tautan ke docs/) diganti; README yang sudah baru tidak ditimpa
            if file.exists() and "docs/instalasi.md" in file.read_text(encoding="utf-8"):
                continue
            cadangkan(file)
            isi = isi.replace("<<TAMPILAN>>", tampilan_readme())
        elif file.exists():
            continue
        if nama == "LICENSE":
            isi = isi.replace("<<NAMA>>", NAMA_PEMBUAT).replace("<<TAHUN>>", str(datetime.now().year))
        tulis(file, isi)
        print(f"  [ok] {nama}")
    (FOLDER / "docs" / "gambar").mkdir(parents=True, exist_ok=True)


def siapkan():
    print("\n=== Menyiapkan proyek untuk GitHub ===")
    if not (FOLDER / "4_run_website.py").exists():
        sys.exit("File ini harus diletakkan di folder proyek (sejajar dengan 4_run_website.py).")
    siapkan_pengaturan()
    siapkan_download()
    siapkan_gitignore()
    siapkan_dokumen()

    if (FOLDER / "model" / "best.pt").exists():
        ukuran = (FOLDER / "model" / "best.pt").stat().st_size / 1e6
        print(f"  [ok] model/best.pt ada ({ukuran:.1f} MB), ikut diunggah")
    else:
        print("  [!] model/best.pt TIDAK ditemukan. Salin model hasil training ke folder model/ sebelum upload,")
        print("      supaya orang lain bisa menjalankan website tanpa training.")
    if FOLDER_CADANGAN.exists():
        print(f"  File lama disalin ke {FOLDER_CADANGAN.relative_to(FOLDER)}")


# ---------------------------------------------------------------
# 3. Upload ke GitHub
# ---------------------------------------------------------------
def git(*argumen, cek=True):
    hasil = subprocess.run(["git", *argumen], cwd=FOLDER, capture_output=True, text=True)
    if cek and hasil.returncode != 0:
        print((hasil.stdout + hasil.stderr).strip())
        raise RuntimeError("git " + " ".join(argumen))
    return hasil


def git_tampil(*argumen):
    """Jalankan git dengan keluaran langsung di layar (untuk push yang bisa meminta login)."""
    return subprocess.run(["git", *argumen], cwd=FOLDER).returncode


def upload():
    print("\n=== Upload ke GitHub ===")
    if not shutil.which("git"):
        sys.exit("Git belum terpasang. Unduh dari https://git-scm.com/downloads, pasang, lalu jalankan lagi.")

    for kunci, label in (("user.name", "Nama"), ("user.email", "Email akun GitHub")):
        if not git("config", kunci, cek=False).stdout.strip():
            nilai = input(f"Identitas Git belum diatur. {label}: ").strip()
            git("config", "--global", kunci, nilai)

    if not (FOLDER / ".git").exists():
        git("init")
    pertama = git("remote", "get-url", "origin", cek=False).returncode != 0
    if pertama:
        print(f"Repository tujuan: {REPO_GITHUB}")
        url = input("Tekan Enter untuk memakai alamat ini, atau tempel alamat lain: ").strip() or REPO_GITHUB

    # Pengaman sebelum upload
    if (FOLDER / ".env").exists() and git("check-ignore", "-q", ".env", cek=False).returncode != 0:
        sys.exit("File .env tidak dilindungi .gitignore. Upload dibatalkan agar API key tidak bocor.")
    git("add", ".")
    diubah = [f for f in git("diff", "--cached", "--name-only").stdout.splitlines() if f]
    besar = [f for f in diubah if (FOLDER / f).exists() and (FOLDER / f).stat().st_size > BATAS_GITHUB_MB * 1e6]
    if ".env" in diubah or besar:
        git("reset", "-q")
        sys.exit("Upload dibatalkan. " + (".env ikut terpilih." if ".env" in diubah else
                 f"File terlalu besar untuk GitHub: {', '.join(besar)}. Tambahkan ke .gitignore."))

    print(f"{len(diubah)} file baru/berubah akan diunggah.")
    if "model/best.pt" in git("ls-files").stdout.splitlines():
        print("model/best.pt ikut diunggah.")

    if diubah:
        if pertama:
            pesan = "Versi pertama: deteksi pohon dari daun dengan YOLOv8"
        else:
            pesan = input("Catatan perubahan (Enter = 'Perbarui proyek'): ").strip() or "Perbarui proyek"
        git("commit", "-q", "-m", pesan)
    elif not pertama:
        print("Tidak ada perubahan baru sejak upload terakhir.")

    git("branch", "-M", "main")
    if pertama:
        git("remote", "add", "origin", url)
    # -u selalu dipakai agar upload ulang tetap berhasil walaupun upload pertama sempat gagal
    kode = git_tampil("push", "-u", "origin", "main")

    if kode == 0:
        alamat = git("remote", "get-url", "origin").stdout.strip().removesuffix(".git")
        print(f"\nSelesai. Buka {alamat} untuk melihat hasilnya.")
    else:
        print("\nUpload gagal. Penyebab yang paling sering:")
        print("  - Repository di GitHub tidak kosong (dibuat dengan README). Buat ulang tanpa README.")
        print("  - Login GitHub dibatalkan atau alamat repository salah.")
        print("Perbaiki, lalu jalankan lagi: python upload_github.py")


def main():
    parser = argparse.ArgumentParser(description="Siapkan dan unggah proyek ke GitHub.")
    parser.add_argument("--siapkan", action="store_true", help="hanya menyiapkan file, belum upload")
    parser.add_argument("--upload", action="store_true", help="hanya upload, lewati persiapan")
    arg = parser.parse_args()

    if not arg.upload:
        siapkan()
    if arg.siapkan:
        print("\nPersiapan selesai. Periksa README.md dan docs/, lalu jalankan: python upload_github.py --upload")
        return
    if arg.upload or tanya_ya("\nLanjut upload ke GitHub sekarang?"):
        try:
            upload()
        except RuntimeError as galat:
            print(f"\nPerintah gagal: {galat}")
    else:
        print("Upload dilewati. Jalankan lagi kapan saja: python upload_github.py --upload")

# ===============================================================
# ISI FILE YANG DIBUAT (dokumentasi dan pengaturan repository)
# ===============================================================
GITIGNORE = r"""# ---------- Rahasia ----------
# Berisi API key Roboflow, jangan pernah diunggah
.env

# ---------- Data besar / bisa dibuat ulang ----------
dataset/
hasil_training/
runs/
pilihan_foto/
cadangan_github/

# ---------- Model ----------
# Hanya model hasil training yang diunggah (sekitar 6 MB)
*.pt
!model/best.pt

# ---------- Python ----------
*.log
__pycache__/
*.pyc
venv/
.venv/

# ---------- Sistem operasi dan editor ----------
.DS_Store
Thumbs.db
desktop.ini
.vscode/
.idea/
"""

DOKUMEN = {}

DOKUMEN["README.md"] = r"""# Kenali Pohon dari Daunnya

Sistem deteksi dan klasifikasi jenis pohon berdasarkan bentuk daun menggunakan **YOLOv8**, dilengkapi website edukasi interaktif. Sistem ini dibuat untuk pohon-pohon di **Lab Merdeka Universitas Negeri Surabaya (belakang Rektorat)**.

Dekatkan satu helai daun ke kamera. Sistem mengenali pohonnya, mengajak pengguna menebak lewat permainan singkat, lalu membuka kartu pohon lengkap: nama latin, klasifikasi, asal, habitat, ciri daun, bunga, buah dan biji, cara berkembang biak, manfaat, dan galeri foto.

---

## Fitur

- **Deteksi real-time** dari webcam, atau dari foto yang diunggah
- **14 jenis pohon**: angsana, bakau hitam, glodokan, jati, kelengkeng, kupu-kupu, matoa, melati tempel, melinjo, nangka, pisang, sawo, sirsak, tabebuya ungu
- **Permainan "tebak pohon misteri"**: 3 soal tentang ciri daun sebelum nama pohon dibuka, ditambah 2 soal bonus dan album bintang
- **Kartu pohon** dengan galeri foto (pohon, daun, bunga, buah) dan 5 tab informasi
- **Kamus istilah daun** bergambar (jenis, bentuk, tepi daun)
- **Data edukasi terpisah** di `data/pohon.json`: bisa diubah tanpa training ulang

<<TAMPILAN>>

---

## Mulai cepat

Butuh **Python 3.10 atau 3.11** dan **Git**. Untuk detail tiap langkah, lihat [docs/instalasi.md](docs/instalasi.md).

```bash
# 1. Ambil kode
git clone https://github.com/mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya.git
cd Edukasi-mengenali-pohon-dari-daunnya

# 2. Buat lingkungan Python dan pasang library
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Mac / Linux
pip install -r requirements.txt

# 3. Jalankan website (model hasil training sudah tersedia di model/best.pt)
python 4_run_website.py
```

Buka **http://127.0.0.1:5000** di browser, tekan **Nyalakan kamera**, lalu dekatkan satu helai daun ke kamera.

Ingin melatih model sendiri dari dataset? Isi API key Roboflow di file `.env`, lalu jalankan `python 1_download_data.py` dan `python 2_train_yolo.py`. Langkah lengkapnya ada di [docs/penggunaan.md](docs/penggunaan.md).

---

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [Instalasi](docs/instalasi.md) | Memasang Python, Git, library, dan menyiapkan API key |
| [Penggunaan](docs/penggunaan.md) | Download dataset, training, tes deteksi, menjalankan website, mode permainan |
| [Data pohon dan foto](docs/data-pohon.md) | Format `pohon.json`, menambah pohon, mengisi foto galeri |
| [SOP pengambilan foto](docs/sop-foto.md) | Aturan foto untuk dataset, foto galeri, dan cara demo |
| [Metodologi](docs/metodologi.md) | Latar belakang, alur sistem, deteksi dan klasifikasi, library, evaluasi |
| [Menjalankan di komputer lain (deploy)](docs/deploy.md) | Cara orang lain menjalankan program, akses dari HP lewat WiFi, masalah umum |
| [Upload ke GitHub](docs/upload-github.md) | Cara mengunggah dan memperbarui proyek ini di GitHub |

---

## Struktur folder

```
Edukasi-mengenali-pohon-dari-daunnya/
├── README.md               ← halaman utama dokumentasi (file ini)
├── requirements.txt        ← daftar library dan versinya
├── pengaturan.py           ← semua pengaturan (epoch, kamera, port, dll)
├── .env.example            ← contoh file API key (salin menjadi .env)
│
├── 1_download_data.py      ← langkah 1: download dataset dari Roboflow
├── 2_train_yolo.py         ← langkah 2: training YOLOv8
├── 3_run_yolo.py           ← langkah 3: tes deteksi lewat jendela kamera
├── 4_run_website.py        ← langkah 4: menjalankan website edukasi
│
├── data_pohon.py           ← fungsi membaca dan melengkapi data pohon
├── unduh_foto_pohon.py     ← alat bantu mengunduh foto galeri berlisensi terbuka
├── upload_github.py        ← menyiapkan dan mengunggah proyek ke GitHub
│
├── data/pohon.json         ← data edukasi 14 pohon
├── model/best.pt           ← model hasil training
├── templates/index.html    ← halaman website
├── static/                 ← CSS, JavaScript, ikon, dan foto galeri
└── docs/                   ← dokumentasi lengkap dan gambar
```

Folder `dataset/` dan `hasil_training/` muncul setelah langkah 1 dan 2. Keduanya tidak diunggah ke GitHub karena ukurannya besar dan bisa dibuat ulang.

---

## Cara kerja singkat

```
Kamera ─► OpenCV ─► YOLOv8 (deteksi + klasifikasi) ─► kelas + keyakinan
                                                            │
Browser ◄── video berkotak deteksi                          ▼
Browser ◄── permainan dan kartu pohon ◄──── dicocokkan dengan data/pohon.json
```

YOLOv8 menemukan letak daun (kotak/bounding box) sekaligus menentukan jenis pohonnya (kelas dan tingkat keyakinan) dalam satu kali proses. Penjelasan lengkap ada di [docs/metodologi.md](docs/metodologi.md).

---

## Teknologi

| Library | Fungsi |
|---|---|
| [Ultralytics YOLOv8](https://docs.ultralytics.com) (PyTorch) | Training dan deteksi daun |
| [Roboflow](https://roboflow.com) | Pengelolaan dan download dataset berlabel |
| [OpenCV](https://opencv.org) | Membaca kamera dan mengolah gambar |
| [Flask](https://flask.palletsprojects.com) | Server website |
| HTML, CSS, JavaScript | Tampilan website (tanpa framework) |

---

## Hasil training

| Metrik | Nilai |
|---|---|
| Precision | *isi dari hasil training* |
| Recall | *isi dari hasil training* |
| mAP50 | *isi dari hasil training* |
| mAP50-95 | *isi dari hasil training* |

Grafik lengkap (loss, mAP, confusion matrix) dibuat otomatis di `hasil_training/daun_pohon/`. Salin `results.png` dan `confusion_matrix.png` ke `docs/gambar/` jika ingin ditampilkan di sini.

---

## Kredit

- Dataset daun dikelola di Roboflow.
- Foto galeri dari iNaturalist dan Wikimedia Commons dengan lisensi Creative Commons. Daftar pemotret dan lisensinya ada di `static/foto/SUMBER_FOTO.csv`.
- Dibuat oleh Mukhammad Junizar Firmansyah, S1 Teknik Elektro, Universitas Negeri Surabaya.

Kode program menggunakan [lisensi MIT](LICENSE).
"""

DOKUMEN["docs/instalasi.md"] = r"""# Instalasi

[← Kembali ke README](../README.md)

Panduan ini untuk memasang program dari nol di laptop atau PC.

## 1. Kebutuhan

| Kebutuhan | Keterangan |
|---|---|
| Sistem operasi | Windows 10/11, macOS, atau Linux |
| Python | 3.10 atau 3.11 (minimal 3.9) |
| Git | Untuk mengambil kode dari GitHub |
| Webcam | Bawaan laptop atau kamera USB |
| RAM | Minimal 4 GB, disarankan 8 GB |
| GPU NVIDIA | Tidak wajib. Hanya mempercepat training |
| Ruang disk | Sekitar 3 GB (library PyTorch cukup besar) |

## 2. Pasang Python

1. Unduh Python 3.11 dari https://www.python.org/downloads/
2. Saat memasang di Windows, **centang "Add python.exe to PATH"**.
3. Periksa di terminal (Command Prompt / PowerShell / Terminal):
   ```bash
   python --version
   ```
   Hasilnya harus `Python 3.10.x` atau `Python 3.11.x`. Di Mac/Linux, perintahnya mungkin `python3`.

## 3. Pasang Git

1. Unduh dari https://git-scm.com/downloads lalu pasang dengan pilihan bawaan.
2. Periksa:
   ```bash
   git --version
   ```

## 4. Ambil kode program

```bash
git clone https://github.com/mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya.git
cd Edukasi-mengenali-pohon-dari-daunnya
```

Tanpa Git, kode juga bisa diunduh dari halaman GitHub lewat tombol **Code › Download ZIP**, lalu diekstrak.

## 5. Buat lingkungan Python (virtual environment)

Lingkungan terpisah membuat library proyek ini tidak bercampur dengan proyek lain.

```bash
python -m venv venv
```

Aktifkan setiap kali membuka terminal baru:

```bash
venv\Scripts\activate          # Windows (Command Prompt / PowerShell)
source venv/bin/activate       # Mac / Linux
```

Jika berhasil, muncul tulisan `(venv)` di awal baris terminal.

> Windows PowerShell menolak `activate` karena "running scripts is disabled"? Jalankan sekali:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## 6. Pasang library

```bash
pip install -r requirements.txt
```

Isi `requirements.txt`:

| Library | Versi | Fungsi |
|---|---|---|
| ultralytics | ≥ 8.3.0 | YOLOv8 (sudah termasuk PyTorch, NumPy, PyYAML) |
| roboflow | ≥ 1.1.0 | Download dataset |
| flask | ≥ 3.0.0 | Website |
| opencv-python | ≥ 4.8.0 | Kamera dan gambar |

Proses ini butuh beberapa menit karena PyTorch berukuran besar.

**Punya GPU NVIDIA dan ingin training lebih cepat?** Pasang PyTorch versi CUDA sesuai petunjuk di https://pytorch.org/get-started/locally/ sebelum menjalankan perintah di atas.

## 7. Siapkan API key Roboflow (hanya untuk download dataset)

Langkah ini **hanya diperlukan jika ingin mengunduh dataset dan training ulang**. Untuk sekadar menjalankan website dengan `model/best.pt` yang sudah ada, lewati langkah ini.

1. Salin file `.env.example` menjadi `.env`:
   ```bash
   copy .env.example .env         # Windows
   cp .env.example .env           # Mac / Linux
   ```
2. Buka `.env`, lalu isi API key:
   ```
   ROBOFLOW_API_KEY=api_key_kamu
   ```
   API key ada di Roboflow: **Settings › API Keys**.

File `.env` sudah terdaftar di `.gitignore`, jadi tidak akan ikut terunggah ke GitHub.

## 8. Periksa instalasi

```bash
python -c "import ultralytics, flask, cv2; print('Siap:', ultralytics.__version__)"
```

Jika muncul `Siap: 8.x.x`, instalasi berhasil. Lanjut ke [Penggunaan](penggunaan.md).
"""

DOKUMEN["docs/penggunaan.md"] = r"""# Penggunaan

[← Kembali ke README](../README.md)

Program terdiri dari 4 langkah berurutan. Jalankan semua perintah dari folder proyek dengan virtual environment aktif (lihat [Instalasi](instalasi.md)).

```
1_download_data.py  →  2_train_yolo.py  →  3_run_yolo.py (opsional)  →  4_run_website.py
   dataset              model/best.pt          tes deteksi                  website
```

Jika `model/best.pt` sudah ada, langsung ke **Langkah 4**.

---

## Langkah 1. Download dataset

```bash
python 1_download_data.py
```

Yang dilakukan:
1. Mengunduh dataset daun format YOLOv8 dari Roboflow ke folder `dataset/`
2. Merapikan path di `dataset/data.yaml` agar langsung bisa dipakai training
3. Menampilkan jumlah foto train/valid/test dan daftar kelas
4. Menambahkan isian kosong di `data/pohon.json` untuk kelas yang belum punya data edukasi

Butuh API key di file `.env`. Jika folder `dataset/` sudah ada, download dilewati. Hapus folder itu jika ingin mengunduh ulang.

## Langkah 2. Training YOLOv8

```bash
python 2_train_yolo.py
```

- Model awal `yolov8n.pt` (sudah dilatih dengan dataset COCO) dilatih ulang dengan foto daun. Teknik ini disebut *transfer learning*.
- Model terbaik otomatis disalin ke `model/best.pt`.
- Grafik hasil (loss, precision, recall, mAP, confusion matrix) ada di `hasil_training/daun_pohon/`.

Perkiraan waktu: beberapa menit dengan GPU, sekitar 1 jam atau lebih dengan CPU. Untuk percobaan cepat, kecilkan `EPOCHS` di `pengaturan.py`, misalnya menjadi 10.

> **Tidak punya GPU?** Training bisa dilakukan di Google Colab (GPU gratis). Unggah folder proyek, jalankan langkah 1 dan 2 di Colab, lalu unduh `model/best.pt` dan simpan di folder `model/` di laptop.

## Langkah 3. Tes deteksi (opsional)

```bash
python 3_run_yolo.py              # pakai webcam
python 3_run_yolo.py daun.jpg     # pakai foto
```

Membuka jendela berisi gambar berkotak deteksi. Tekan `q` untuk menutup. Langkah ini berguna untuk memastikan model bekerja sebelum menjalankan website.

## Langkah 4. Jalankan website

```bash
python 4_run_website.py
```

Buka **http://127.0.0.1:5000** di browser. Untuk menghentikan website, tekan `Ctrl + C` di terminal.

### Menggunakan website

1. Tekan **Nyalakan kamera**.
2. Dekatkan **satu helai daun** ke kamera (jarak 20–30 cm, latar polos), tahan sekitar 2 detik.
3. Untuk daun berikutnya, jauhkan dulu daun sebelumnya dari kamera sekitar 3 detik.
4. Jika kamera bermasalah, pakai tombol **Unggah foto daun**.

### Pilihan "Saat daun dikenali"

| Pilihan | Yang terjadi |
|---|---|
| **Main tebak-tebakan dulu** (bawaan) | Nama pohon dirahasiakan, kotak di video juga tanpa nama. Pengguna menjawab 3 soal, lalu kartu pohon dibuka |
| **Langsung tampilkan pohonnya** | Jendela sorotan berisi foto dan ringkasan pohon langsung muncul |
| **Isi kartu saja** | Hanya kartu pohon di samping kamera yang berganti |

### Permainan "tebak pohon misteri"

1. **Soal 1, amati daunnya**: daun tunggal, majemuk menyirip, atau majemuk menjari?
2. **Soal 2, amati bentuknya**: bentuk helai (atau anak daun) paling mirip yang mana?
3. **Soal 3, tebak pohonnya**: pilih nama pohon berdasarkan petunjuk ciri-cirinya.
4. Kartu pohon terbuka dengan cap **Ditemukan**, lalu tersedia **2 soal bonus**.

Setiap jawaban benar memberi 1 bintang (maksimal 5). Skor terbaik tiap pohon tersimpan di browser dan tampil di bagian **Koleksi pohon**. Tombol **Lewati** tersedia jika waktu presentasi terbatas.

### Bagian halaman website

| Bagian | Isi |
|---|---|
| Kamera | Video dengan kotak deteksi, tombol kamera dan unggah foto |
| Kartu pohon | Galeri foto, nama, deskripsi, tab **Daun**, **Pohon**, **Bunga dan biji**, **Klasifikasi**, **Manfaat** |
| Koleksi pohon | Ke-14 pohon beserta bintang dari permainan, bisa disaring daun tunggal atau majemuk |
| Kenali istilah daun | Kamus bergambar jenis, bentuk, dan tepi daun |
| Bagaimana komputer mengenali daun? | Alur kerja sistem |

---

## Pengaturan

Semua pengaturan ada di `pengaturan.py`:

| Pengaturan | Fungsi | Nilai awal |
|---|---|---|
| `MODEL_AWAL` | Ukuran YOLOv8: `yolov8n.pt` (ringan), `yolov8s.pt`, `yolov8m.pt` (lebih akurat, lebih lambat) | `yolov8n.pt` |
| `EPOCHS` | Jumlah putaran training | 50 |
| `UKURAN_GAMBAR` | Ukuran gambar saat training (piksel) | 640 |
| `BATCH` | Gambar per langkah training. Kecilkan jika memori kurang | 16 |
| `DEVICE` | `None` otomatis, `"cpu"`, atau `0` untuk GPU pertama | `None` |
| `PATIENCE` | Training berhenti jika sekian epoch tidak ada peningkatan | 20 |
| `CONFIDENCE` | Batas keyakinan minimal agar daun dianggap terdeteksi | 0.5 |
| `KAMERA` | Nomor kamera: 0 = webcam laptop, 1 = kamera USB | 0 |
| `HOST`, `PORT` | Alamat website. `HOST = "0.0.0.0"` agar bisa dibuka dari HP | `127.0.0.1`, 5000 |
| `NAMA_LOKASI` | Nama lokasi yang tampil di website | Lab Merdeka UNESA |
| `SOROTAN_TUTUP_OTOMATIS` | Detik sampai jendela sorotan menutup sendiri, `0` = tidak | 15 |

API key Roboflow tidak ditulis di `pengaturan.py`, melainkan di file `.env`.
"""

DOKUMEN["docs/data-pohon.md"] = r"""# Data pohon dan foto galeri

[← Kembali ke README](../README.md)

Semua informasi yang tampil di website diambil dari `data/pohon.json`, dan foto dari `static/foto/`. Keduanya **bisa diubah tanpa training ulang**. Setelah mengedit, cukup muat ulang halaman website.

## Format satu pohon

```json
"kupu_kupu": {
  "nama": "Kupu-kupu",
  "nama_latin": "Bauhinia purpurea",
  "nama_lain": "Daun kupu-kupu, suwoto (Jawa), purple orchid tree",
  "deskripsi": "Pohon kecil yang daunnya terbelah di ujung ...",
  "klasifikasi": { "kingdom": "Plantae", "divisi": "Magnoliophyta", "kelas": "Magnoliopsida",
                   "ordo": "Fabales", "famili": "Fabaceae", "genus": "Bauhinia" },
  "asal": "Daratan Asia (India, Myanmar, dan Cina)",
  "habitat": "Daerah tropis yang cukup sinar matahari ...",
  "tinggi": "Pohon kecil, hingga sekitar 10 m",
  "tinggi_maks": 10,
  "profil_daun": { "jenis": "tunggal", "bentuk": "berlekuk_dua", "tepi": "rata" },
  "ciri_daun": ["Daun tunggal hampir bulat, terbelah dalam di bagian ujung", "..."],
  "ciri_pohon": "Pohon kecil hingga sedang dengan tajuk bulat dan rapat.",
  "bunga": "Bunga ungu hingga merah muda dengan 5 kelopak ...",
  "buah_biji": "Buah polong pipih memanjang 20–25 cm ...",
  "perkembangbiakan": ["Generatif: dari biji di dalam polong", "Vegetatif: stek batang"],
  "manfaat": ["Tanaman hias dan peneduh taman", "..."],
  "fakta_unik": "Di Filipina pohon ini disebut alibangbang ...",
  "petunjuk": "Daunku terbelah di ujung sehingga mirip sepasang sayap yang membentang.",
  "kuis": [
    { "tanya": "Kenapa pohon ini disebut kupu-kupu?",
      "pilihan": ["Daunnya mirip sayap kupu-kupu", "Banyak kupu-kupu bertelur di sana", "Bunganya bisa terbang"],
      "jawaban": 0,
      "penjelasan": "Daunnya terbelah di ujung sehingga tampak seperti sepasang sayap kupu-kupu." }
  ],
  "lokasi": "Lab Merdeka UNESA, belakang Rektorat",
  "galeri": { "pohon": "kupu_kupu_pohon.jpg", "daun": "kupu_kupu_daun.jpg",
              "bunga": "kupu_kupu_bunga.jpg", "buah": "kupu_kupu_buah.jpg" }
}
```

## Aturan pengisian

1. **Kunci** (tulisan sebelum titik dua, misalnya `"kupu_kupu"`) harus sama dengan nama kelas di dataset: huruf kecil, spasi dan tanda hubung diganti `_`. Contoh: kelas `bakau hitam` → `bakau_hitam`.
2. Isian yang dikosongkan (`""` atau `[]`) tidak ditampilkan di website.
3. `tinggi_maks` berupa angka dalam meter, dipakai untuk gambar perbandingan tinggi pohon dengan orang.
4. `profil_daun` hanya boleh diisi pilihan berikut:

   | Isian | Pilihan |
   |---|---|
   | `jenis` | `tunggal`, `majemuk_menyirip`, `majemuk_menyirip_ganda`, `majemuk_menjari` |
   | `bentuk` | `lanset`, `jorong`, `bulat_telur`, `bulat_telur_terbalik`, `berlekuk_dua`, `memanjang` |
   | `tepi` | `rata`, `bergerigi`, `bergelombang`, atau `""` jika belum yakin |

   Untuk daun majemuk, `bentuk` diisi bentuk anak daunnya. Isian ini juga menjadi jawaban soal 1 dan 2 di permainan.
5. `petunjuk` dipakai di soal 3 permainan. **Jangan tulis nama pohonnya di sini.**
6. `kuis` berisi soal bonus. `jawaban` adalah nomor urut pilihan yang benar, dimulai dari 0. Urutan pilihan diacak otomatis saat bermain.
7. Gunakan validator JSON (misalnya https://jsonlint.com) jika website gagal dibuka setelah mengedit. Kesalahan yang paling sering terjadi adalah lupa koma atau tanda kutip.

## Menambah pohon baru

1. Tambahkan foto daun pohon baru ke dataset di Roboflow, beri label, lalu buat versi dataset baru.
2. Ubah `ROBOFLOW_VERSION` di `pengaturan.py` ke versi baru, hapus folder `dataset/`, lalu jalankan `python 1_download_data.py`. Isian kosong untuk kelas baru otomatis ditambahkan ke `pohon.json`.
3. Training ulang: `python 2_train_yolo.py`.
4. Lengkapi data pohon baru di `pohon.json` mengikuti format di atas.

## Foto galeri

Simpan foto di `static/foto/` dengan nama:

| File | Isi foto | Dipakai di |
|---|---|---|
| `<kunci>_pohon.jpg` | Pohon utuh | Galeri, jendela sorotan, kartu terbuka di permainan |
| `<kunci>_daun.jpg` | Daun | Galeri |
| `<kunci>_bunga.jpg` | Bunga | Galeri |
| `<kunci>_buah.jpg` | Buah atau biji | Galeri |

Contoh: `jati_daun.jpg`, `tabebuya_ungu_bunga.jpg`. Foto yang belum ada otomatis diganti ilustrasi, dan `4_run_website.py` menyebutkan berapa foto yang belum ada saat dijalankan. Aturan foto ada di [SOP pengambilan foto](sop-foto.md#2-foto-galeri-website).

### Mengunduh foto otomatis

Skrip `unduh_foto_pohon.py` mencari foto berlisensi terbuka dari iNaturalist dan Wikimedia Commons (butuh internet):

```bash
python unduh_foto_pohon.py                       # semua pohon, 6 kandidat per bagian
python unduh_foto_pohon.py --pohon jati nangka   # pohon tertentu saja
python unduh_foto_pohon.py --pilih jati daun 3   # ganti foto daun jati dengan kandidat nomor 3
```

- Kandidat nomor 1 langsung disalin ke `static/foto/`.
- Semua kandidat bisa dilihat di `pilihan_foto/index.html`.
- Nama pemotret dan lisensi tercatat di `static/foto/SUMBER_FOTO.csv`. Cantumkan sumber ini saat presentasi atau publikasi.
"""

DOKUMEN["docs/sop-foto.md"] = r"""# SOP pengambilan foto

[← Kembali ke README](../README.md)

Kualitas model sangat ditentukan oleh kualitas foto dataset. Dokumen ini berisi tiga SOP: foto untuk dataset, foto untuk galeri website, dan cara menggunakan kamera saat demo.

## 1. Foto dataset (untuk training)

### Objek
- Satu helai daun **utuh beserta tangkainya**.
- Untuk **daun majemuk** (angsana, kelengkeng, matoa, tabebuya ungu), foto **seluruh susunan anak daun beserta ibu tangkainya**, karena ciri pembedanya ada pada susunan itu.
- Ambil daun dewasa yang sehat. Daun muda dan daun tua boleh ditambahkan sebagai variasi.

### Kamera dan cahaya
| Aturan | Nilai |
|---|---|
| Jarak kamera ke daun | 20–40 cm |
| Ukuran daun di bingkai | Mengisi sekitar 30–70% bingkai |
| Resolusi | Minimal 640 × 640 piksel, format JPG |
| Fokus | Tajam, tidak buram |
| Cahaya | Cahaya alami yang terang. Hindari bayangan keras dan cahaya dari belakang daun |
| Flash | Jangan dipakai, karena daun mengkilap (sawo, nangka, melati tempel) memantulkan cahaya |

### Variasi (agar model tidak hanya hafal satu kondisi)
- Sisi atas dan sisi bawah daun
- Berbagai sudut: tegak lurus dan sedikit miring
- Berbagai latar: masih di pohon, dipegang tangan, di atas kertas putih atau meja
- Berbagai waktu: pagi dan siang

### Jumlah dan kebersihan data
- Jumlah foto tiap kelas **seimbang**. Sebagai patokan awal, minimal 100 foto per kelas. Kelas yang fotonya jauh lebih banyak membuat model cenderung menebak kelas itu.
- **Hindari foto kembar** (duplikat atau hampir sama persis). Foto kembar yang masuk ke data train sekaligus data test membuat hasil evaluasi terlihat lebih bagus dari kenyataan.
- Buang foto yang buram, gelap, atau daunnya terpotong.

### Pelabelan (di Roboflow)
- Kotak (bounding box) **rapat** mengelilingi seluruh helai daun, termasuk tangkai.
- **Satu kotak per daun.** Semua daun yang terlihat jelas di foto diberi label.
- Nama kelas konsisten: huruf kecil, sama persis dengan daftar kelas, misalnya `bakau hitam`, `tabebuya ungu`.
- Pembagian data, misalnya 70% train, 20% valid, 10% test.

## 2. Foto galeri website

| Aturan | Nilai |
|---|---|
| Orientasi | Mendatar (landscape), rasio 3:2 |
| Resolusi | Lebar minimal 1600 piksel |
| Format | JPG |
| Nama file | `<kunci>_<bagian>.jpg`, contoh `jati_daun.jpg` |
| Lokasi | `static/foto/` |

Isi tiap bagian:
- **Pohon**: pohon utuh terlihat dari batang sampai tajuk, diambil dari jarak agak jauh.
- **Daun**: close-up daun dengan latar polos atau masih di ranting.
- **Bunga**: close-up bunga yang sedang mekar.
- **Buah**: buah atau biji, boleh dibelah agar bagian dalamnya terlihat.

Foto dari internet hanya boleh yang berlisensi terbuka (Creative Commons), dan sumbernya dicatat di `static/foto/SUMBER_FOTO.csv`.

## 3. Saat demo (menggunakan website)

1. Ruangan terang. Hindari membelakangi jendela.
2. Siapkan latar polos di belakang daun, misalnya kertas putih atau dinding.
3. Pegang **satu helai daun**, 20–30 cm dari kamera, sisi atas menghadap kamera.
4. Tahan sekitar **2 detik** sampai permainan atau sorotan muncul.
5. Untuk daun berikutnya, **jauhkan dulu** daun sebelumnya sekitar 3 detik.
6. Jika kamera bermasalah, gunakan **Unggah foto daun**.
7. Sebelum presentasi, uji semua daun yang akan dibawa dan bawa cadangan foto daun di laptop.
"""

DOKUMEN["docs/metodologi.md"] = r"""# Metodologi

[← Kembali ke README](../README.md)

## 1. Latar belakang

Lab Merdeka UNESA memiliki beragam jenis pohon, dari pohon buah seperti nangka dan matoa sampai pohon peneduh seperti angsana dan tabebuya. Namun, sebagian besar pengunjung, termasuk mahasiswa, belum dapat mengenali pohon-pohon tersebut. Papan nama tidak selalu tersedia, dan informasinya umumnya hanya berupa nama.

Daun dipilih sebagai dasar pengenalan karena tersedia hampir sepanjang tahun, sedangkan bunga dan buah hanya muncul pada musim tertentu. Ciri daun seperti jenis, bentuk, dan tepinya juga sudah lama digunakan dalam botani untuk mengidentifikasi tumbuhan. Proyek ini menggabungkan pengetahuan tersebut dengan *computer vision* agar pengenalan dapat dilakukan secara real-time melalui kamera.

## 2. Tujuan

1. Membangun model YOLOv8 untuk mendeteksi dan mengklasifikasi 14 jenis pohon berdasarkan daunnya.
2. Menyajikan hasil pengenalan dalam website edukasi yang interaktif.
3. Meningkatkan keterlibatan pengguna melalui permainan tebak pohon sebelum informasi pohon ditampilkan.

## 3. Alur sistem

```
Kamera ─► OpenCV membaca frame ─► YOLOv8 ─► kotak + kelas + keyakinan
                                                   │
                                                   ▼
Browser ◄── permainan dan kartu pohon ◄── dicocokkan dengan data/pohon.json
```

Semua proses berjalan di laptop, sehingga tidak memerlukan internet saat digunakan.

## 4. Dataset

| Aspek | Keterangan |
|---|---|
| Sumber | Roboflow, format YOLOv8 |
| Jumlah kelas | 14: angsana, bakau hitam, glodokan, jati, kelengkeng, kupu kupu, matoa, melati tempel, melinjo, nangka, pisang, sawo, sirsak, tabebuya ungu |
| Label | Bounding box mengelilingi setiap daun |
| Pembagian | Train, valid, test (jumlah ditampilkan oleh `1_download_data.py`) |

Aturan pengambilan foto ada di [SOP pengambilan foto](sop-foto.md).

## 5. Training

| Parameter | Nilai | Alasan |
|---|---|---|
| Model awal | `yolov8n.pt` (pretrained COCO) | Transfer learning: lebih cepat dan tetap akurat dengan data terbatas. Versi nano paling ringan sehingga bisa real-time di laptop |
| Epoch | 50 | Jumlah putaran mempelajari seluruh dataset |
| Ukuran gambar | 640 piksel | Ukuran standar YOLOv8 |
| Batch | 16 | Jumlah gambar per langkah |
| Early stopping | 20 epoch | Training berhenti jika tidak ada peningkatan, mencegah overfitting |
| Output | `model/best.pt` | Bobot dengan hasil validasi terbaik |

## 6. Deteksi dan klasifikasi

Sistem melakukan dua pekerjaan sekaligus:

| Pekerjaan | Pertanyaan | Keluaran |
|---|---|---|
| **Deteksi** | Di mana daunnya? | Bounding box (koordinat kotak) |
| **Klasifikasi** | Daun pohon apa? | Nama kelas dan nilai keyakinan (confidence) |

YOLOv8 adalah detektor **satu tahap (one-stage)** dan **anchor-free**, sehingga keduanya dihasilkan dalam satu kali proses:

1. **Backbone** mengekstrak ciri gambar seperti tepi daun, pola tulang daun, dan bentuk helai.
2. **Neck** menggabungkan ciri dari berbagai ukuran (multi-skala), sehingga daun besar maupun kecil tetap terdeteksi.
3. **Head** (decoupled) mengeluarkan dua hasil terpisah: koordinat kotak dan peluang untuk setiap kelas.

Aturan pengambilan keputusan di sistem ini:
- Hasil dengan keyakinan di bawah **0,5** diabaikan (`CONFIDENCE` di `pengaturan.py`).
- Jika ada beberapa daun dalam satu frame, dipakai yang **keyakinannya tertinggi**.
- Hasil dianggap **stabil** jika kelas yang sama muncul **2 kali berturut-turut** (sekitar 1,4 detik). Ini mencegah tampilan berganti-ganti karena satu frame yang salah.
- Nama kelas dicocokkan dengan kunci di `data/pohon.json` untuk menampilkan data edukasi.

## 7. Website

| Bagian | Teknologi | Fungsi |
|---|---|---|
| Server | Flask | Menjalankan model dan menyediakan halaman |
| `/video` | MJPEG stream | Siaran kamera berkotak deteksi |
| `/deteksi` | JSON, diambil browser setiap 0,7 detik | Hasil deteksi terbaru |
| `/unggah` | POST foto | Deteksi dari foto (cadangan jika kamera bermasalah) |
| Tampilan | HTML, CSS, JavaScript | Permainan, kartu pohon, koleksi, kamus istilah |

Pada mode permainan, server menggambar kotak deteksi **tanpa nama pohon** agar jawaban tidak bocor sebelum pengguna menjawab.

## 8. Library

| Library | Versi | Fungsi |
|---|---|---|
| Ultralytics | ≥ 8.3.0 | YOLOv8: training dan deteksi |
| PyTorch | ikut Ultralytics | Mesin deep learning di balik YOLOv8 |
| Roboflow | ≥ 1.1.0 | Download dataset berlabel |
| OpenCV | ≥ 4.8.0 | Membaca kamera, mengolah dan mengubah gambar ke JPG |
| Flask | ≥ 3.0.0 | Server website |
| NumPy, PyYAML | ikut Ultralytics | Data gambar dan file `data.yaml` |

## 9. Evaluasi

| Metrik | Arti |
|---|---|
| Precision | Dari semua tebakan model, berapa persen yang benar |
| Recall | Dari semua daun yang ada, berapa persen yang berhasil ditemukan |
| mAP50 | Rata-rata ketepatan kotak dan kelas dengan batas tumpang tindih (IoU) 50% |
| mAP50-95 | Rata-rata ketepatan pada batas IoU 50% sampai 95% (lebih ketat) |
| Confusion matrix | Kelas mana yang sering tertukar |

Semua grafik dibuat otomatis di `hasil_training/daun_pohon/` setelah training.

## 10. Keterbatasan dan pengembangan

- Model hanya mengenali 14 kelas yang ada di dataset. Daun dari pohon lain bisa dikira salah satu dari 14 kelas tersebut.
- Akurasi menurun pada cahaya gelap, daun rusak, atau beberapa daun yang bertumpuk.
- Pengembangan selanjutnya: menambah kelas dan data, serta membuat versi online atau aplikasi HP agar kamera pengunjung dapat langsung digunakan.
"""

DOKUMEN["docs/deploy.md"] = r"""# Menjalankan di komputer lain (deploy)

[← Kembali ke README](../README.md)

Panduan untuk orang lain (dosen, teman, pengelola lab) yang ingin menjalankan program ini dari GitHub.

## Pilihan cara menjalankan

| Cara | Cocok untuk | Butuh training? |
|---|---|---|
| **A. Jalankan website saja** | Demo dan presentasi | Tidak, memakai `model/best.pt` dari GitHub |
| **B. Ulangi dari dataset** | Mempelajari atau mengembangkan model | Ya |
| **C. Buka dari HP lewat WiFi** | Pengunjung lab ikut mencoba | Tidak |

---

## A. Jalankan website saja (paling cepat)

```bash
git clone https://github.com/mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya.git
cd Edukasi-mengenali-pohon-dari-daunnya

python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Mac / Linux

pip install -r requirements.txt
python 4_run_website.py
```

Buka **http://127.0.0.1:5000**. Tidak perlu API key Roboflow dan tidak perlu internet setelah library terpasang.

Detail tiap langkah ada di [Instalasi](instalasi.md).

## B. Ulangi dari dataset

Setelah langkah A:

1. Salin `.env.example` menjadi `.env`, lalu isi `ROBOFLOW_API_KEY` dengan API key Roboflow milik sendiri. Dataset di Roboflow harus bisa diakses oleh akun tersebut. Jika dataset bersifat privat, minta pemilik dataset untuk membagikannya, atau ganti `ROBOFLOW_WORKSPACE`, `ROBOFLOW_PROJECT`, dan `ROBOFLOW_VERSION` di `pengaturan.py`.
2. Jalankan berurutan:
   ```bash
   python 1_download_data.py
   python 2_train_yolo.py
   python 4_run_website.py
   ```

Penjelasan tiap langkah ada di [Penggunaan](penggunaan.md).

## C. Buka dari HP lewat WiFi yang sama

Website tetap berjalan di laptop, tetapi bisa dibuka dari HP atau laptop lain yang tersambung ke WiFi yang sama.

1. Ubah di `pengaturan.py`:
   ```python
   HOST = "0.0.0.0"
   ```
2. Jalankan `python 4_run_website.py`.
3. Cari alamat IP laptop:
   - Windows: `ipconfig`, lihat **IPv4 Address** (misalnya `192.168.1.10`)
   - Mac/Linux: `ip addr` atau `ifconfig`
4. Di HP, buka `http://192.168.1.10:5000`.
5. Jika Windows menampilkan peringatan firewall, pilih **Allow access** untuk jaringan Private.

Catatan:
- Video yang tampil adalah **kamera laptop**, bukan kamera HP. Untuk memakai daun dari HP, gunakan tombol **Unggah foto daun**, yang di HP bisa langsung membuka kamera.
- Beberapa WiFi kampus memisahkan perangkat (client isolation) sehingga HP tidak bisa membuka alamat laptop. Gunakan hotspot HP atau router sendiri.

---

## Menjalankan sebagai pameran di lab

Untuk laptop atau mini PC yang dipasang di lab:
- Buat file `jalankan.bat` di folder proyek berisi:
  ```bat
  cd /d "%~dp0"
  call venv\Scripts\activate.bat
  python 4_run_website.py
  ```
  Letakkan shortcut file ini di folder Startup Windows (`Win + R`, ketik `shell:startup`) agar website menyala otomatis saat komputer dinyalakan.
- Buka browser dalam mode layar penuh (`F11`) di alamat `http://127.0.0.1:5000`.
- Pilih mode **Main tebak-tebakan dulu** agar pengunjung ikut menjawab.

---

## Masalah umum

**`ModuleNotFoundError` saat menjalankan skrip**
Virtual environment belum aktif. Jalankan `venv\Scripts\activate` (Windows) atau `source venv/bin/activate` (Mac/Linux), lalu ulangi.

**Model belum ada / `model/best.pt` tidak ditemukan**
Pastikan file `model/best.pt` ikut terunduh dari GitHub, atau jalankan training (cara B).

**Kamera tidak menyala / layar hitam**
Tutup aplikasi lain yang memakai kamera (Zoom, Meet, aplikasi Kamera). Untuk kamera USB, ubah `KAMERA = 1` di `pengaturan.py`. Di Mac, izinkan Terminal mengakses kamera di **System Settings › Privacy & Security › Camera**.

**`3_run_yolo.py` error "The function is not implemented"**
Library roboflow ikut memasang `opencv-python-headless` yang tidak bisa membuka jendela. Perbaiki dengan:
```bash
pip uninstall -y opencv-python-headless opencv-python
pip install opencv-python
```
Website (`4_run_website.py`) tidak terpengaruh masalah ini.

**Port 5000 sudah dipakai** (sering terjadi di Mac karena AirPlay)
Ubah `PORT = 5001` di `pengaturan.py`, lalu buka `http://127.0.0.1:5001`.

**Training error "out of memory" atau sangat lambat**
Kecilkan `BATCH` menjadi 8 atau 4 di `pengaturan.py`, atau training di Google Colab.

**Daun sulit terdeteksi**
Gunakan latar polos, cahaya terang, dan satu helai daun saja (lihat [SOP](sop-foto.md#3-saat-demo-menggunakan-website)). Bisa juga turunkan `CONFIDENCE` menjadi 0.3.

**Daun terdeteksi, tetapi kartu bertuliskan data belum diisi**
Kunci di `data/pohon.json` belum sama dengan nama kelas dataset. Lihat [Data pohon](data-pohon.md#aturan-pengisian).

**Website tidak terbuka setelah mengedit `pohon.json`**
Kemungkinan ada kesalahan penulisan JSON (lupa koma atau tanda kutip). Periksa dengan https://jsonlint.com.
"""

DOKUMEN["docs/upload-github.md"] = r"""# Upload ke GitHub

[← Kembali ke README](../README.md)

Panduan mengunggah proyek ini ke GitHub untuk pertama kali, lalu memperbaruinya.

## Apa saja yang diunggah?

| Diunggah | Tidak diunggah (diatur `.gitignore`) |
|---|---|
| Semua kode `.py`, `templates/`, `static/` | `.env` (berisi API key Roboflow) |
| `data/pohon.json` | `dataset/` (besar, bisa diunduh ulang) |
| `model/best.pt` (sekitar 6 MB) | `hasil_training/`, `runs/` |
| Foto galeri di `static/foto/` | `pilihan_foto/` |
| `README.md`, `docs/`, `LICENSE` | `venv/`, `__pycache__/`, file `.pt` lain |
| `upload_github.py` | `cadangan_github/` (salinan file lama) |

Sebelum upload, pastikan `model/best.pt` sudah ada di folder `model/` agar orang lain bisa langsung menjalankan website.

## Persiapan (sekali saja)

1. **Akun GitHub**: daftar di https://github.com
2. **Pasang Git**: https://git-scm.com/downloads
3. **Buat repository kosong**:
   - Buka https://github.com/new
   - Repository name: `Edukasi-mengenali-pohon-dari-daunnya`
   - Pilih **Public** (bisa dilihat dosen dan siapa saja) atau **Private**
   - **Jangan** centang "Add a README file", ".gitignore", atau "license", karena semuanya sudah ada di proyek
   - Tekan **Create repository**, lalu salin alamatnya, misalnya `https://github.com/mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya.git`

## Cara 1: pakai skrip (paling mudah)

Jalankan dari folder proyek:
```bash
python upload_github.py
```

Skrip akan:
1. Menanyakan nama dan email jika Git belum pernah diatur di komputer ini
2. Menanyakan alamat repository GitHub (tempel alamat dari langkah persiapan)
3. Memeriksa bahwa `.env` tidak ikut terunggah dan tidak ada file di atas 100 MB
4. Mengunggah semua file

Saat pertama kali, akan muncul jendela login GitHub di browser. Login dan izinkan akses.

**Memperbarui setelah ada perubahan**: jalankan perintah yang sama. Skrip mendeteksi bahwa proyek sudah pernah diunggah, lalu hanya meminta catatan perubahan.

## Cara 2: perintah Git manual

Upload pertama:
```bash
git config --global user.name "Nama Kamu"
git config --global user.email "email@akun-github.com"

git init
git add .
git commit -m "Versi pertama: deteksi pohon dari daun dengan YOLOv8"
git branch -M main
git remote add origin https://github.com/mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya.git
git push -u origin main
```

Memperbarui:
```bash
git add .
git commit -m "Tulis apa yang diubah"
git push
```

Periksa file yang akan diunggah sebelum commit:
```bash
git status
```
Pastikan `.env` dan `dataset/` **tidak** ada di daftar.

## Cara 3: GitHub Desktop (tanpa terminal)

1. Pasang GitHub Desktop dari https://desktop.github.com dan login.
2. **File › Add local repository**, pilih folder proyek. Jika diminta, pilih **create a repository**.
3. Tulis ringkasan di kolom **Summary**, tekan **Commit to main**.
4. Tekan **Publish repository**, pilih Public atau Private.
5. Setelah ada perubahan: tulis ringkasan, **Commit**, lalu **Push origin**.

## Setelah upload

- Bagikan alamat repository ke dosen, yaitu https://github.com/mjunizarf-coder/Edukasi-mengenali-pohon-dari-daunnya
- Halaman repository otomatis menampilkan `README.md` sebagai dokumentasi utama.

## Jika API key terlanjur terunggah

Jika file berisi API key pernah terunggah ke repository publik, menghapus filenya saja tidak cukup karena masih tersimpan di riwayat Git. Buat API key baru di Roboflow (**Settings › API Keys**), hapus key lama, lalu simpan key baru di `.env`.
"""

DOKUMEN[".gitattributes"] = r"""# Akhir baris otomatis menyesuaikan sistem operasi
* text=auto
"""

DOKUMEN[".env.example"] = r"""# Salin file ini menjadi .env lalu isi dengan API key Roboflow milikmu.
# File .env tidak ikut diunggah ke GitHub.
ROBOFLOW_API_KEY=isi_api_key_roboflow_di_sini
"""

DOKUMEN["LICENSE"] = r"""MIT License

Copyright (c) <<TAHUN>> <<NAMA>>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


if __name__ == "__main__":
    main()