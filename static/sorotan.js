// =========================================================
// Sorotan: jendela besar berisi foto pohon dan keterangannya
// yang muncul otomatis saat daun berhasil dikenali.
// Dipanggil dari script.js lewat bukaSorotan(...).
// =========================================================

const sorotan = document.getElementById("sorotan");
const ambil = (id) => document.getElementById(id);
let timerSorotan = null;

function isiBaris(idNilai, idBaris, teks) {
  ambil(idNilai).textContent = teks || "";
  ambil(idBaris).hidden = !teks;
}

// Ringkasan daun, contoh: "Tunggal, lanset, tepi rata"
function ringkasDaun(profil = {}) {
  const nama = (kelompok) => (ISTILAH[kelompok].pilihan[profil[kelompok]] || {}).nama;
  const bagian = [];
  if (nama("jenis")) bagian.push(nama("jenis"));
  if (nama("bentuk")) bagian.push(nama("bentuk").toLowerCase());
  if (nama("tepi")) bagian.push("tepi " + nama("tepi").toLowerCase());
  return bagian.join(", ");
}

function bukaSorotan(kunci, kelas, keyakinan, sumber = "kamera") {
  const pohon = DATA_POHON[kunci] || { nama: kelas };
  const famili = (pohon.klasifikasi || {}).famili;

  ambil("sorotanStatus").textContent =
    sumber === "foto" ? "Daun dikenali dari foto" : "Daun berhasil dikenali";
  ambil("sorotanAngka").textContent = Math.round(keyakinan * 100) + "%";
  ambil("sorotanLatin").textContent = pohon.nama_latin || "";
  ambil("sorotanNama").textContent = pohon.nama || kelas;
  ambil("sorotanFamili").textContent = famili ? "Famili " + famili : "";
  ambil("sorotanDeskripsi").textContent =
    pohon.deskripsi || "Data edukasi pohon ini belum diisi di data/pohon.json.";
  isiBaris("sorotanDaun", "sorotanBarisDaun", ringkasDaun(pohon.profil_daun));
  isiBaris("sorotanTinggi", "sorotanBarisTinggi", pohon.tinggi);
  isiBaris("sorotanAsal", "sorotanBarisAsal", pohon.asal);

  // Foto pohon utuh dari galeri. Jika belum ada, tampilkan ilustrasi pohon.
  const fileFoto = (pohon.galeri || {}).pohon || pohon.foto;
  const foto = ambil("sorotanFoto");
  const ilustrasi = ambil("sorotanIlustrasi");
  foto.hidden = true;
  ilustrasi.hidden = false;
  ambil("sorotanCatatanFoto").textContent = fileFoto
    ? `Foto pohon belum tersedia. Simpan fotonya di static/foto/${fileFoto}`
    : "Foto pohon belum tersedia.";
  if (fileFoto) {
    foto.onload = () => { foto.hidden = false; ilustrasi.hidden = true; };
    foto.src = "/static/foto/" + fileFoto;
    foto.alt = "Foto pohon " + (pohon.nama || kelas);
  }

  if (!sorotan.open) sorotan.showModal();

  // Animasi cap diulang setiap pohon baru disorot
  sorotan.classList.remove("baru");
  void sorotan.offsetWidth;
  sorotan.classList.add("baru");

  aturTutupOtomatis();
}

function tutupSorotan() {
  clearTimeout(timerSorotan);
  if (sorotan.open) sorotan.close();
}

// Garis kuning di bawah sorotan memendek sampai sorotan menutup sendiri
function aturTutupOtomatis() {
  clearTimeout(timerSorotan);
  const garis = ambil("sorotanWaktu");
  garis.hidden = TUTUP_OTOMATIS_DETIK <= 0;
  if (TUTUP_OTOMATIS_DETIK <= 0) return;

  garis.style.animation = "none";
  void garis.offsetWidth;
  garis.style.animation = `hitung-mundur ${TUTUP_OTOMATIS_DETIK}s linear forwards`;
  timerSorotan = setTimeout(tutupSorotan, TUTUP_OTOMATIS_DETIK * 1000);
}

ambil("tombolTutup").addEventListener("click", tutupSorotan);

ambil("tombolSelengkapnya").addEventListener("click", () => {
  tutupSorotan();
  ambil("label").scrollIntoView({ behavior: "smooth", block: "start" });
});

// Klik di luar kotak sorotan juga menutupnya
sorotan.addEventListener("click", (e) => {
  if (e.target === sorotan) tutupSorotan();
});

// Tombol Esc menutup dialog bawaan browser, hentikan juga timernya
sorotan.addEventListener("close", () => clearTimeout(timerSorotan));
