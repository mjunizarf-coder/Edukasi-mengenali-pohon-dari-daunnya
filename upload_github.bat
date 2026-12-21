@echo off
REM ==============================================================
REM  UPLOAD PROYEK KE GITHUB (Windows)
REM  Klik dua kali file ini, atau jalankan di terminal: upload_github.bat
REM    - Pertama kali : membuat repository Git lalu mengunggah semua file
REM    - Berikutnya   : mengunggah perubahan terbaru saja
REM  Syarat: Git terpasang (https://git-scm.com/downloads) dan
REM          repository KOSONG sudah dibuat di github.com
REM  Panduan lengkap: docs/upload-github.md
REM ==============================================================
setlocal
cd /d "%~dp0"

where git >nul 2>nul || goto :tanpa_git
git config user.name >nul 2>nul || call :atur_identitas

REM Pengaman: file .env (berisi API key) tidak boleh ikut terunggah
if exist ".env" git check-ignore -q .env 2>nul
if exist ".env" if errorlevel 1 if exist ".git" goto :env_bocor

if exist ".git" goto :perbarui

:pertama
echo.
echo === Upload pertama ===
set URL=
set /p URL=Tempel alamat repository GitHub (contoh https://github.com/akun/deteksi-pohon-daun.git): 
if "%URL%"=="" goto :pertama
git init
git check-ignore -q .env 2>nul
if exist ".env" if errorlevel 1 goto :env_bocor
git add .
git commit -m "Versi pertama: deteksi pohon dari daun dengan YOLOv8"
git branch -M main
git remote add origin "%URL%"
git push -u origin main
goto :selesai

:perbarui
echo.
echo === Upload perubahan ===
git status --short
set PESAN=
set /p PESAN=Tulis catatan perubahan (Enter = Perbarui proyek): 
if "%PESAN%"=="" set PESAN=Perbarui proyek
git add .
git commit -m "%PESAN%"
git push
goto :selesai

:atur_identitas
echo Identitas Git belum diatur (cukup sekali per komputer).
set /p NAMA=Nama: 
set /p SUREL=Email akun GitHub: 
git config --global user.name "%NAMA%"
git config --global user.email "%SUREL%"
exit /b 0

:env_bocor
echo File .env tidak terlindungi .gitignore. Upload dibatalkan agar API key tidak bocor.
pause
exit /b 1

:tanpa_git
echo Git belum terpasang. Unduh dan pasang dari https://git-scm.com/downloads
pause
exit /b 1

:selesai
echo.
echo Selesai. Buka halaman repository di GitHub untuk melihat hasilnya.
pause
