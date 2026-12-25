# Data pohon dan foto galeri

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
2. Ubah `ROBOFLOW_VERSION` di `pengaturan.py` ke versi baru, pindahkan folder `dataset/` lama ke lokasi cadangan, lalu jalankan `python 1_download_data.py`. Isian kosong untuk kelas baru otomatis ditambahkan ke `pohon.json`.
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

Skrip `tools/unduh_foto_pohon.py` mencari foto berlisensi terbuka dari iNaturalist dan Wikimedia Commons (butuh internet):

```bash
python tools/unduh_foto_pohon.py                       # semua pohon, 6 kandidat per bagian
python tools/unduh_foto_pohon.py --pohon jati nangka   # pohon tertentu saja
python tools/unduh_foto_pohon.py --pilih jati daun 3   # ganti foto daun jati dengan kandidat nomor 3
```

- Kandidat nomor 1 langsung disalin ke `static/foto/`.
- Semua kandidat bisa dilihat di `pilihan_foto/index.html`.
- Nama pemotret dan lisensi tercatat di `static/foto/SUMBER_FOTO.csv`. Cantumkan sumber ini saat presentasi atau publikasi.
