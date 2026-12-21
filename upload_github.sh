#!/usr/bin/env bash
# ==============================================================
#  UPLOAD PROYEK KE GITHUB (Mac / Linux)
#  Jalankan:  bash upload_github.sh
#    - Pertama kali : membuat repository Git lalu mengunggah semua file
#    - Berikutnya   : mengunggah perubahan terbaru saja
#  Syarat: Git terpasang dan repository KOSONG sudah dibuat di github.com
#  Panduan lengkap: docs/upload-github.md
# ==============================================================
set -e
cd "$(dirname "$0")"

command -v git >/dev/null || { echo "Git belum terpasang: https://git-scm.com/downloads"; exit 1; }

if ! git config user.name >/dev/null; then
  echo "Identitas Git belum diatur (cukup sekali per komputer)."
  read -rp "Nama: " NAMA
  read -rp "Email akun GitHub: " SUREL
  git config --global user.name "$NAMA"
  git config --global user.email "$SUREL"
fi

if [ ! -d .git ]; then
  echo "=== Upload pertama ==="
  read -rp "Tempel alamat repository GitHub (contoh https://github.com/akun/deteksi-pohon-daun.git): " URL
  git init
  if [ -f .env ] && ! git check-ignore -q .env; then
    echo "File .env tidak terlindungi .gitignore. Upload dibatalkan agar API key tidak bocor."; exit 1
  fi
  git add .
  git commit -m "Versi pertama: deteksi pohon dari daun dengan YOLOv8"
  git branch -M main
  git remote add origin "$URL"
  git push -u origin main
else
  echo "=== Upload perubahan ==="
  git status --short
  read -rp "Tulis catatan perubahan (Enter = Perbarui proyek): " PESAN
  git add .
  git commit -m "${PESAN:-Perbarui proyek}" || echo "Tidak ada perubahan baru."
  git push
fi
echo "Selesai. Buka halaman repository di GitHub untuk melihat hasilnya."
