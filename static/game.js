// =========================================================
// Permainan "Tebak pohon misteri"
// Saat daun dikenali, nama pohonnya disembunyikan dulu.
// Pemain menjawab 3 soal: 2 soal mengamati daun, 1 soal
// menebak pohon dari petunjuk. Setelah itu kartu pohon
// dibuka, lalu ada soal bonus dari "kuis" di data/pohon.json.
// Bintang disimpan di browser sebagai album jelajah.
// Dipanggil dari script.js lewat mulaiPermainan(...).
// =========================================================

const permainan = document.getElementById("permainan");
const el = (id) => document.getElementById(id);

const MAKS_BINTANG = 5;   // 3 soal utama + 2 soal bonus
const KUNCI_ALBUM = "kenaliPohon.album";

// Pengecoh bentuk daun dipilih yang mudah dibedakan dari jawabannya
const PENGECOH_BENTUK = {
  jorong: ["lanset", "berlekuk_dua", "memanjang"],
  bulat_telur: ["lanset", "berlekuk_dua", "memanjang"],
  bulat_telur_terbalik: ["lanset", "berlekuk_dua", "memanjang"],
  lanset: ["jorong", "berlekuk_dua", "bulat_telur"],
  berlekuk_dua: ["lanset", "jorong", "memanjang"],
  memanjang: ["berlekuk_dua", "bulat_telur", "lanset"],
};
const JENIS_DAUN = ["tunggal", "majemuk_menyirip", "majemuk_menjari"];

let main = null;   // keadaan permainan yang sedang berjalan

// Acak urutan isi daftar (tanpa mengubah daftar aslinya)
function acak(daftar) {
  const salinan = [...daftar];
  for (let i = salinan.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [salinan[i], salinan[j]] = [salinan[j], salinan[i]];
  }
  return salinan;
}

const namaJenis = (kunci) => (kunci === "tunggal" ? "Daun tunggal" : "Majemuk " + namaIstilah("jenis", kunci).toLowerCase());

// ---------- Menyusun soal ----------
function buatSoal(kunci) {
  const pohon = DATA_POHON[kunci];
  const profil = pohon.profil_daun || {};
  const soal = [];

  // Soal 1: jenis daun (bisa dijawab dengan melihat daunnya)
  if (profil.jenis) {
    soal.push({
      judul: "Perhatikan daunnya. Termasuk jenis daun apa?",
      pilihan: acak(JENIS_DAUN).map((j) => ({ teks: namaJenis(j), ikon: j, benar: j === profil.jenis })),
      penjelasan: ISTILAH.jenis.pilihan[profil.jenis].keterangan,
    });
  }

  // Soal 2: bentuk helai (atau bentuk anak daun pada daun majemuk)
  if (profil.bentuk && PENGECOH_BENTUK[profil.bentuk]) {
    const majemuk = (profil.jenis || "").startsWith("majemuk");
    const pengecoh = acak(PENGECOH_BENTUK[profil.bentuk]).slice(0, 2);
    soal.push({
      judul: majemuk ? "Bentuk anak daunnya paling mirip yang mana?" : "Bentuk helai daunnya paling mirip yang mana?",
      pilihan: acak([profil.bentuk, ...pengecoh]).map((b) => ({
        teks: namaIstilah("bentuk", b), ikon: b, benar: b === profil.bentuk,
      })),
      penjelasan: ISTILAH.bentuk.pilihan[profil.bentuk].keterangan,
    });
  }

  // Soal 3: tebak pohonnya dari petunjuk. Pengecoh diutamakan yang jenis daunnya sama.
  const lain = acak(Object.keys(DATA_POHON).filter((k) => k !== kunci));
  const mirip = lain.filter((k) => (DATA_POHON[k].profil_daun || {}).jenis === profil.jenis);
  const pengecoh = [...mirip, ...lain.filter((k) => !mirip.includes(k))].slice(0, 2);
  soal.push({
    judul: "Dari ciri-cirinya, menurutmu ini pohon apa?",
    petunjuk: pohon.petunjuk || pohon.deskripsi || "",
    pilihan: acak([kunci, ...pengecoh]).map((k) => ({ teks: DATA_POHON[k].nama, benar: k === kunci })),
    penjelasan: `Ini ${pohon.nama} (${pohon.nama_latin || "nama latin belum diisi"}).`,
    terakhir: true,
  });
  return soal;
}

function buatSoalBonus(kunci) {
  return (DATA_POHON[kunci].kuis || []).slice(0, 2).map((k) => ({
    judul: k.tanya,
    pilihan: acak(k.pilihan.map((teks, i) => ({ teks, benar: i === k.jawaban }))),
    penjelasan: k.penjelasan || "",
  }));
}

// ---------- Album bintang (tersimpan di browser) ----------
function bacaAlbum() {
  try { return JSON.parse(localStorage.getItem(KUNCI_ALBUM)) || {}; }
  catch { return {}; }
}

function simpanAlbum(kunci, bintang) {
  const album = bacaAlbum();
  album[kunci] = Math.max(album[kunci] ?? 0, bintang);   // simpan skor terbaik
  try { localStorage.setItem(KUNCI_ALBUM, JSON.stringify(album)); } catch { /* mode privat */ }
  perbaruiAlbum();
}

function teksBintang(jumlah, maks = MAKS_BINTANG) {
  return "★".repeat(jumlah) + "☆".repeat(Math.max(0, maks - jumlah));
}

function perbaruiAlbum() {
  const album = bacaAlbum();
  const ditemukan = Object.keys(album).filter((k) => k in DATA_POHON);
  const total = Object.keys(DATA_POHON).length;
  const bintang = ditemukan.reduce((jumlah, k) => jumlah + album[k], 0);

  el("albumJumlah").textContent = ditemukan.length;
  el("albumBintang").textContent = bintang;
  el("albumIsi").style.width = (total ? (ditemukan.length / total) * 100 : 0) + "%";
  el("albumUlang").hidden = ditemukan.length === 0;

  document.querySelectorAll("[data-bintang-untuk]").forEach((tanda) => {
    const kunci = tanda.dataset.bintangUntuk;
    const ada = kunci in album;
    tanda.hidden = !ada;
    tanda.textContent = ada ? teksBintang(album[kunci]) : "";
    tanda.setAttribute("aria-label", ada ? `${album[kunci]} dari ${MAKS_BINTANG} bintang` : "");
    tanda.closest(".tag").classList.toggle("ditemukan", ada);
  });
}

el("albumUlang").addEventListener("click", () => {
  if (!confirm("Hapus semua bintang di album ini?")) return;
  try { localStorage.removeItem(KUNCI_ALBUM); } catch { /* abaikan */ }
  perbaruiAlbum();
});

// ---------- Tampilan permainan ----------
function gambarBintang() {
  const wadah = el("mainBintang");
  wadah.innerHTML = "";
  for (let i = 0; i < MAKS_BINTANG; i++) {
    wadah.insertAdjacentHTML("beforeend", ikon("bintang", i < main.bintang ? "bintang isi" : "bintang"));
  }
  wadah.setAttribute("aria-label", `${main.bintang} dari ${MAKS_BINTANG} bintang`);
}

// Gambar kiri: daun misteri saat soal, foto pohon saat kartu terbuka
function aturGambar(tahap) {
  const pohon = DATA_POHON[main.kunci];
  const img = el("mainCuplikan");
  const ilustrasi = el("mainIlustrasi");
  el("mainGambar").dataset.tahap = tahap;
  el("mainMisteri").hidden = tahap !== "soal";
  el("mainDicap").hidden = tahap === "soal";

  if (tahap === "soal") {
    ilustrasi.innerHTML = ikon("tunggal", "main-ikon samar");
    if (main.gambar) {
      img.src = main.gambar;
      img.alt = "Daun yang terdeteksi kamera";
      img.hidden = false;
      ilustrasi.hidden = true;
    } else {
      img.hidden = true;
      ilustrasi.hidden = false;
    }
    el("mainKeteranganGambar").textContent = main.gambar
      ? "Daun misteri. Amati bentuknya untuk menjawab."
      : "Daun misteri. Amati daun yang kamu pegang untuk menjawab.";
    return;
  }

  // Kartu terbuka: foto pohon utuh, atau ilustrasi jika fotonya belum ada
  const fileFoto = (pohon.galeri || {}).pohon || pohon.foto;
  ilustrasi.innerHTML = ikon("pohon", "main-ikon");
  img.hidden = true;
  ilustrasi.hidden = false;
  el("mainKeteranganGambar").textContent = fileFoto
    ? `Foto pohon belum ada. Simpan di static/foto/${fileFoto}`
    : "";
  if (fileFoto) {
    img.onload = () => { img.hidden = false; ilustrasi.hidden = true; el("mainKeteranganGambar").textContent = pohon.nama; };
    img.onerror = () => { img.hidden = true; };
    img.src = "/static/foto/" + fileFoto;
    img.alt = "Foto pohon " + pohon.nama;
  }
}

function tampilkanSoal() {
  const soal = main.daftar[main.nomor];
  const bonus = main.tahap === "bonus";
  el("mainSoal").hidden = false;
  el("mainHasil").hidden = true;
  el("mainLangkah").textContent = bonus
    ? `Soal bonus ${main.nomor + 1} dari ${main.daftar.length}`
    : `Soal ${main.nomor + 1} dari ${main.daftar.length}`;
  el("mainJudul").textContent = soal.judul;
  el("mainPetunjuk").hidden = !soal.petunjuk;
  el("mainPetunjuk").textContent = soal.petunjuk ? `Petunjuk: “${soal.petunjuk}”` : "";
  el("mainUmpan").hidden = true;
  el("mainLanjut").hidden = true;
  el("mainLewati").hidden = bonus;

  const wadah = el("mainPilihan");
  wadah.classList.toggle("berikon", soal.pilihan.some((p) => p.ikon));
  wadah.innerHTML = "";
  soal.pilihan.forEach((pilihan, i) => {
    const tombol = document.createElement("button");
    tombol.type = "button";
    tombol.className = "main-opsi";
    tombol.innerHTML = (pilihan.ikon ? ikon(pilihan.ikon, "opsi-ikon") : "") + `<span>${pilihan.teks}</span>`;
    tombol.addEventListener("click", () => jawab(i));
    wadah.appendChild(tombol);
  });
  wadah.querySelector("button").focus();
}

function jawab(indeks) {
  const soal = main.daftar[main.nomor];
  const benar = soal.pilihan[indeks].benar;
  const jawabanBenar = soal.pilihan.find((p) => p.benar).teks;

  el("mainPilihan").querySelectorAll("button").forEach((tombol, i) => {
    tombol.disabled = true;
    if (soal.pilihan[i].benar) tombol.classList.add("benar");
    else if (i === indeks) tombol.classList.add("salah");
  });

  if (benar) {
    main.bintang++;
    gambarBintang();
    el("mainBintang").children[main.bintang - 1].classList.add("baru");   // animasi bintang baru
  }
  const umpan = el("mainUmpan");
  umpan.dataset.hasil = benar ? "benar" : "salah";
  umpan.innerHTML = (benar ? "<strong>Benar!</strong> " : `<strong>Belum tepat.</strong> Jawabannya ${jawabanBenar}. `) + soal.penjelasan;
  umpan.hidden = false;

  const habis = main.nomor === main.daftar.length - 1;
  const lanjut = el("mainLanjut");
  lanjut.textContent = !habis ? "Soal berikutnya" : main.tahap === "bonus" ? "Lihat hasil akhir" : "Buka kartu pohon";
  lanjut.hidden = false;
  lanjut.focus();
}

function lanjutkan() {
  if (main.nomor < main.daftar.length - 1) {
    main.nomor++;
    tampilkanSoal();
  } else {
    bukaKartu();
  }
}

// Kartu pohon terbuka setelah soal utama (atau soal bonus) selesai
function bukaKartu() {
  const pohon = DATA_POHON[main.kunci];
  const sesudahBonus = main.tahap === "bonus";
  main.tahap = "hasil";
  simpanAlbum(main.kunci, main.bintang);
  tampilkanPohon(main.kunci, main.kelas, main.keyakinan);   // isi kartu di halaman utama

  el("mainSoal").hidden = true;
  el("mainHasil").hidden = false;
  el("mainLangkah").textContent = "Kartu pohon terbuka";
  aturGambar("hasil");

  const maks = sesudahBonus || main.lewati ? MAKS_BINTANG : 3;
  el("mainSkor").textContent = main.lewati
    ? "Kamu melewati soalnya. Coba lagi lain kali untuk mengumpulkan bintang."
    : `Kamu mengumpulkan ${main.bintang} dari ${maks} bintang.`;
  el("mainLatin").textContent = pohon.nama_latin || "";
  el("mainNama").textContent = pohon.nama || main.kelas;
  const famili = (pohon.klasifikasi || {}).famili;
  el("mainFamili").textContent = famili ? "Famili " + famili : "";
  el("mainDeskripsi").textContent = pohon.deskripsi || "";

  // Soal bonus hanya sekali dan hanya jika kuisnya ada
  const adaBonus = !sesudahBonus && !main.lewati && (pohon.kuis || []).length > 0;
  el("mainBonus").hidden = !adaBonus;
  el("mainBonus").textContent = `Soal bonus (+${Math.min(2, (pohon.kuis || []).length)} bintang)`;
  (adaBonus ? el("mainBonus") : el("mainKartu")).focus();

  permainan.classList.remove("terbuka");
  void permainan.offsetWidth;
  permainan.classList.add("terbuka");
}

function mulaiBonus() {
  main.tahap = "bonus";
  main.daftar = buatSoalBonus(main.kunci);
  main.nomor = 0;
  tampilkanSoal();
}

// ---------- Dipanggil dari script.js ----------
function mulaiPermainan(kunci, kelas, keyakinan, gambar = null) {
  if (!DATA_POHON[kunci]) {           // pohon tanpa data: langsung tampilkan kartunya
    tampilkanPohon(kunci, kelas, keyakinan);
    return;
  }
  main = { kunci, kelas, keyakinan, gambar, bintang: 0, nomor: 0, tahap: "soal", lewati: false };
  main.daftar = buatSoal(kunci);
  permainan.classList.remove("terbuka");
  if (!permainan.open) permainan.showModal();
  aturGambar("soal");
  gambarBintang();
  tampilkanSoal();   // fokus langsung ke pilihan jawaban pertama
}

const permainanBerjalan = () => permainan.open;

el("mainLanjut").addEventListener("click", lanjutkan);
el("mainLewati").addEventListener("click", () => { main.lewati = true; bukaKartu(); });
el("mainBonus").addEventListener("click", mulaiBonus);
el("mainKartu").addEventListener("click", () => {
  permainan.close();
  el("label").scrollIntoView({ behavior: "smooth", block: "start" });
});
el("mainTutup").addEventListener("click", () => permainan.close());

perbaruiAlbum();
