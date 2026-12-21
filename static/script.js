// =========================================================
// Logika halaman: menyalakan kamera, menanyakan hasil deteksi
// ke server, lalu menampilkan data pohon di kartu label.
// DATA_POHON dikirim dari server (lihat index.html),
// ISTILAH dan ikon() berasal dari istilah.js,
// bukaSorotan() dari sorotan.js, mulaiPermainan() dari game.js.
// =========================================================

const $ = (id) => document.getElementById(id);

const layar = $("layar");
const video = $("video");
const statusEl = $("status");
const teksStatus = $("teksStatus");
const tombolKamera = $("tombolKamera");
const inputFoto = $("inputFoto");
const label = $("label");

let kameraMenyala = false;
let pengecek = null;       // timer untuk menanyakan hasil deteksi
let kunciTampil = null;    // pohon yang sedang tampil di kartu

// Penanda untuk sorotan otomatis
let calonKunci = null;     // pohon yang terdeteksi pada pengecekan terakhir
let jumlahSama = 0;        // berapa kali berturut-turut pohon yang sama terdeteksi
let jumlahKosong = 0;      // berapa kali berturut-turut tidak ada daun
let kunciDisorot = null;   // pohon yang terakhir dimunculkan di sorotan
const DETEKSI_STABIL = 2;  // sorotan muncul setelah 2x berturut-turut (sekitar 1,4 detik)

// Pilihan "Saat daun dikenali": tebak, sorot, atau kartu
const mode = () => document.querySelector('input[name="mode"]:checked').value;

const persen = (angka) => Math.round(angka * 100) + "%";
const namaPohon = (hasil) => (DATA_POHON[hasil.kunci] || {}).nama || hasil.kelas;

function aturStatus(teks, keadaan) {
  teksStatus.textContent = teks;
  statusEl.dataset.keadaan = keadaan;
}

// ---------- Kamera ----------
// Pada mode tebak, kotak deteksi di video tidak diberi nama pohon
const alamatVideo = () => `/video?label=${mode() === "tebak" ? 0 : 1}&t=${Date.now()}`;

function nyalakanKamera() {
  video.src = alamatVideo();
  layar.classList.add("menyala");
  kameraMenyala = true;
  tombolKamera.textContent = "Matikan kamera";
  aturStatus("Mencari daun…", "mencari");
  calonKunci = null;
  jumlahSama = 0;
  kunciDisorot = null;
  pengecek = setInterval(cekDeteksi, 700);
}

function matikanKamera() {
  video.removeAttribute("src");   // memutus video, server otomatis melepas kamera
  layar.classList.remove("menyala");
  kameraMenyala = false;
  tombolKamera.textContent = "Nyalakan kamera";
  clearInterval(pengecek);
  aturStatus("Kamera mati", "mati");
}

async function cekDeteksi() {
  try {
    const jawaban = await fetch("/deteksi");
    const hasil = await jawaban.json();
    if (!kameraMenyala) return;
    if (hasil.ada) {
      if (mode() === "tebak") {
        // Nama pohon dirahasiakan sampai pemain selesai menjawab
        aturStatus("Daun terdeteksi. Jawab pertanyaannya untuk tahu nama pohonnya.", "terdeteksi");
      } else {
        aturStatus(`Terdeteksi: ${namaPohon(hasil)} (${persen(hasil.keyakinan)})`, "terdeteksi");
        tampilkanPohon(hasil.kunci, hasil.kelas, hasil.keyakinan);
      }
      periksaSorotan(hasil);
    } else {
      aturStatus("Mencari daun…", "mencari");
      jumlahSama = 0;
      jumlahKosong++;
      // Daun sudah dijauhkan dari kamera, pohon yang sama boleh disorot lagi
      if (jumlahKosong >= 4) kunciDisorot = null;
    }
  } catch {
    aturStatus("Server tidak merespons. Pastikan 4_run_website.py masih berjalan.", "galat");
  }
}

// Mulai permainan atau sorotan jika pohon yang sama terdeteksi stabil dan belum dimunculkan
function periksaSorotan(hasil) {
  jumlahKosong = 0;
  jumlahSama = hasil.kunci === calonKunci ? jumlahSama + 1 : 1;
  calonKunci = hasil.kunci;

  if (mode() === "kartu" || permainanBerjalan()) return;
  if (jumlahSama >= DETEKSI_STABIL && hasil.kunci !== kunciDisorot) {
    kunciDisorot = hasil.kunci;
    if (mode() === "tebak") mulaiPermainan(hasil.kunci, hasil.kelas, hasil.keyakinan, ambilCuplikan());
    else bukaSorotan(hasil.kunci, hasil.kelas, hasil.keyakinan, "kamera");
  }
}

// Ambil satu gambar dari video kamera untuk ditampilkan di permainan
function ambilCuplikan() {
  try {
    if (!video.naturalWidth) return null;
    const kanvas = document.createElement("canvas");
    kanvas.width = video.naturalWidth;
    kanvas.height = video.naturalHeight;
    kanvas.getContext("2d").drawImage(video, 0, 0);
    return kanvas.toDataURL("image/jpeg", 0.85);
  } catch {
    return null;
  }
}

// Ganti mode saat kamera menyala: video dimuat ulang (dengan atau tanpa nama di kotak)
document.querySelectorAll('input[name="mode"]').forEach((pilihan) => {
  pilihan.addEventListener("change", () => {
    kunciDisorot = null;
    if (kameraMenyala) video.src = alamatVideo();
  });
});

tombolKamera.addEventListener("click", () => {
  kameraMenyala ? matikanKamera() : nyalakanKamera();
});

video.addEventListener("error", () => {
  if (kameraMenyala) aturStatus("Kamera tidak bisa dibuka. Periksa KAMERA di pengaturan.py.", "galat");
});

// ---------- Unggah foto (cadangan jika kamera bermasalah) ----------
$("tombolUnggah").addEventListener("click", () => inputFoto.click());

inputFoto.addEventListener("change", async () => {
  const file = inputFoto.files[0];
  if (!file) return;
  if (kameraMenyala) matikanKamera();
  aturStatus("Memeriksa foto…", "mencari");

  const formulir = new FormData();
  formulir.append("foto", file);
  formulir.append("label", mode() === "tebak" ? "0" : "1");
  try {
    const jawaban = await fetch("/unggah", { method: "POST", body: formulir });
    const hasil = await jawaban.json();
    if (!jawaban.ok) throw new Error(hasil.error);

    video.src = hasil.gambar;
    layar.classList.add("menyala");
    if (hasil.ada && mode() === "tebak") {
      aturStatus("Daun terdeteksi dari foto. Jawab pertanyaannya untuk tahu nama pohonnya.", "terdeteksi");
      mulaiPermainan(hasil.kunci, hasil.kelas, hasil.keyakinan, hasil.gambar);
    } else if (hasil.ada) {
      aturStatus(`Terdeteksi dari foto: ${namaPohon(hasil)} (${persen(hasil.keyakinan)})`, "terdeteksi");
      tampilkanPohon(hasil.kunci, hasil.kelas, hasil.keyakinan);
      if (mode() === "sorot") bukaSorotan(hasil.kunci, hasil.kelas, hasil.keyakinan, "foto");
    } else {
      aturStatus("Tidak ada daun yang dikenali. Coba foto satu helai daun dengan latar polos.", "galat");
    }
  } catch (galat) {
    aturStatus(galat.message || "Foto gagal diperiksa.", "galat");
  }
  inputFoto.value = "";
});

// ---------- Tab di kartu pohon ----------
const tombolTab = document.querySelectorAll('[role="tab"]');

function bukaTab(tombol) {
  tombolTab.forEach((t) => {
    const aktif = t === tombol;
    t.setAttribute("aria-selected", String(aktif));
    $(t.getAttribute("aria-controls")).hidden = !aktif;
  });
}
tombolTab.forEach((t) => t.addEventListener("click", () => bukaTab(t)));

// ---------- Isi kartu pohon ----------
function isiTeks(elemen, teks, wadah = elemen) {
  elemen.textContent = teks || "";
  wadah.hidden = !teks;
}

function isiDaftar(elemen, wadah, daftar) {
  elemen.innerHTML = "";
  (daftar || []).forEach((isi) => {
    const li = document.createElement("li");
    li.textContent = isi;
    elemen.appendChild(li);
  });
  wadah.hidden = !daftar || daftar.length === 0;
}

// Profil daun: semua pilihan ditampilkan, yang cocok dengan pohon ini disorot
function isiProfilDaun(profil = {}) {
  const wadah = $("profilDaun");
  wadah.innerHTML = "";
  for (const [kelompok, isi] of Object.entries(ISTILAH)) {
    const terpilih = profil[kelompok];
    if (!terpilih) continue;
    const pilihan = Object.entries(isi.pilihan)
      .map(([kunci, p]) => `
        <li class="${kunci === terpilih ? "cocok" : ""}" ${kunci === terpilih ? 'aria-current="true"' : ""}>
          ${ikon(kunci)}<span>${p.nama}</span>
        </li>`)
      .join("");
    const info = isi.pilihan[terpilih] || { nama: terpilih, keterangan: "" };
    // Pada daun majemuk, yang dilihat bentuknya adalah anak daun
    const majemuk = (profil.jenis || "").startsWith("majemuk");
    const judul = kelompok === "bentuk" && majemuk ? "Bentuk anak daun" : isi.judul;
    wadah.insertAdjacentHTML("beforeend", `
      <div class="profil-baris">
        <h3>${judul}</h3>
        <ul class="pilihan">${pilihan}</ul>
        <p class="keterangan"><strong>${info.nama}.</strong> ${info.keterangan}</p>
      </div>`);
  }
  wadah.hidden = wadah.children.length === 0;
}

// ---------- Galeri foto: pohon, daun, bunga, buah ----------
const JUDUL_GALERI = { pohon: "pohon", daun: "daun", bunga: "bunga", buah: "buah dan biji" };

function ikonGaleri(bagian, pohon) {
  const profil = pohon.profil_daun || {};
  if (bagian === "pohon") return ikon("pohon", "galeri-ikon tinggi");
  if (bagian === "bunga") return ikon("bunga", "galeri-ikon");
  if (bagian === "buah") return ikon("buah", "galeri-ikon");
  const daun = (profil.jenis || "").startsWith("majemuk") ? profil.jenis : profil.bentuk || "tunggal";
  return ikon(daun, "galeri-ikon");
}

function tampilkanGaleri(bagian) {
  const pohon = DATA_POHON[kunciTampil] || {};
  const galeri = pohon.galeri || { pohon: pohon.foto };
  const file = galeri[bagian];
  const foto = $("galeriFoto");

  document.querySelectorAll("[data-galeri]").forEach((t) => {
    t.setAttribute("aria-pressed", String(t.dataset.galeri === bagian));
  });

  // Ilustrasi tampil dulu, diganti foto jika filenya ada di static/foto
  $("galeriIkon").innerHTML = ikonGaleri(bagian, pohon);
  $("galeriCatatan").textContent = file
    ? `Foto ${JUDUL_GALERI[bagian]} belum ada. Simpan di static/foto/${file}`
    : `Foto ${JUDUL_GALERI[bagian]} belum diisi di data/pohon.json`;
  $("galeriKosong").hidden = false;
  foto.hidden = true;
  if (!file) return;
  foto.onload = () => { foto.hidden = false; $("galeriKosong").hidden = true; };
  foto.onerror = () => { foto.hidden = true; $("galeriKosong").hidden = false; };
  foto.alt = `Foto ${JUDUL_GALERI[bagian]} ${pohon.nama || ""}`;
  foto.src = "/static/foto/" + file;
}

document.querySelectorAll("[data-galeri]").forEach((tombol) => {
  tombol.addEventListener("click", () => tampilkanGaleri(tombol.dataset.galeri));
});

// Perbandingan tinggi pohon dengan orang dewasa (1,7 m)
function isiSkala(tinggiMaks) {
  const ada = tinggiMaks > 0;
  $("skala").hidden = !ada;
  if (!ada) return;
  $("skalaOrang").style.height = (1.7 / tinggiMaks) * 100 + "%";
  $("skalaArea").style.backgroundSize = `100% ${(10 / tinggiMaks) * 100}%`;  // garis tiap 10 m
  $("skalaAtas").textContent = tinggiMaks + " m";
  $("teksSkala").textContent =
    `Pohon setinggi ${tinggiMaks} m kira-kira sama dengan ${Math.round(tinggiMaks / 1.7)} orang dewasa ` +
    `(1,7 m) yang berdiri bertumpuk. Garis tipis menandai setiap 10 m.`;
}

// Tangga klasifikasi dari kingdom sampai spesies
const TINGKAT = [
  ["kingdom", "Kingdom", "kerajaan"],
  ["divisi", "Divisi", ""],
  ["kelas", "Kelas", ""],
  ["ordo", "Ordo", "bangsa"],
  ["famili", "Famili", "suku"],
  ["genus", "Genus", "marga"],
  ["spesies", "Spesies", "jenis"],
];

function isiKlasifikasi(pohon) {
  const takson = { ...(pohon.klasifikasi || {}), spesies: pohon.nama_latin };
  const baris = TINGKAT.map(([kunci, nama, lokal], urutan) => {
    if (!takson[kunci]) return "";
    const miring = kunci === "genus" || kunci === "spesies" ? "miring" : "";
    return `
      <li style="--urutan: ${urutan}">
        <span class="tingkat">${nama}${lokal ? ` <small>(${lokal})</small>` : ""}</span>
        <span class="takson ${miring}">${takson[kunci]}</span>
      </li>`;
  }).join("");
  $("tangga").innerHTML = baris || "<li>Data klasifikasi belum diisi.</li>";
}

function tampilkanPohon(kunci, kelas, keyakinan = null) {
  const pohon = DATA_POHON[kunci] || { nama: kelas };
  const pohonBaru = kunci !== kunciTampil;
  kunciTampil = kunci;

  // Cap keyakinan hanya muncul untuk hasil deteksi, bukan saat memilih dari koleksi
  $("cap").hidden = keyakinan === null;
  if (keyakinan !== null) $("capAngka").textContent = persen(keyakinan);
  if (!pohonBaru) return;

  $("labelKosong").hidden = true;
  $("labelIsi").hidden = false;

  const famili = (pohon.klasifikasi || {}).famili;
  isiTeks($("namaLatin"), pohon.nama_latin);
  isiTeks($("nama"), pohon.nama || kelas);
  isiTeks($("famili"), famili ? "Famili " + famili : "");
  isiTeks($("namaLain"), pohon.nama_lain ? "Nama lain: " + pohon.nama_lain : "");
  isiTeks($("deskripsi"), pohon.deskripsi);

  // Tab Daun
  isiProfilDaun(pohon.profil_daun);
  isiDaftar($("ciriDaun"), $("bagianCiriDaun"), pohon.ciri_daun);

  // Tab Pohon
  isiTeks($("asal"), pohon.asal, $("barisAsal"));
  isiTeks($("habitat"), pohon.habitat, $("barisHabitat"));
  isiTeks($("tinggi"), pohon.tinggi, $("barisTinggi"));
  isiTeks($("lokasi"), pohon.lokasi, $("barisLokasi"));
  isiSkala(pohon.tinggi_maks);
  isiTeks($("ciriPohon"), pohon.ciri_pohon, $("bagianCiriPohon"));

  // Tab Bunga dan biji
  isiTeks($("bunga"), pohon.bunga, $("bagianBunga"));
  isiTeks($("buahBiji"), pohon.buah_biji, $("bagianBuah"));
  isiDaftar($("perkembangbiakan"), $("bagianBiak"), pohon.perkembangbiakan);
  const adaBiji = pohon.bunga || pohon.buah_biji || (pohon.perkembangbiakan || []).length;
  $("tab-biji").hidden = !adaBiji;
  if (!adaBiji && $("tab-biji").getAttribute("aria-selected") === "true") bukaTab($("tab-daun"));

  // Tab Klasifikasi
  isiKlasifikasi(pohon);

  // Tab Manfaat
  isiDaftar($("manfaat"), $("bagianManfaat"), pohon.manfaat);
  isiTeks($("faktaUnik"), pohon.fakta_unik, $("bagianFakta"));

  // Galeri selalu mulai dari foto pohon utuh
  tampilkanGaleri("pohon");

  // Beri catatan jika data edukasi masih kosong
  const adaData = pohon.nama_latin || (pohon.ciri_daun || []).length > 0;
  $("catatan").hidden = Boolean(adaData);

  // Tandai pohon yang sama di daftar koleksi
  document.querySelectorAll(".tag").forEach((tag) => {
    tag.setAttribute("aria-pressed", String(tag.dataset.kunci === kunci));
  });

  // Jalankan animasi "dicap" sekali
  label.classList.remove("baru");
  void label.offsetWidth;
  label.classList.add("baru");
}

// ---------- Koleksi ----------
document.querySelectorAll(".tag").forEach((tag) => {
  tag.addEventListener("click", () => {
    tampilkanPohon(tag.dataset.kunci, tag.dataset.kunci);
    label.scrollIntoView({ behavior: "smooth", block: "start" });
  });
});

// Saring koleksi berdasarkan jenis daun
document.querySelectorAll("[data-saring]").forEach((tombol) => {
  tombol.addEventListener("click", () => {
    const saring = tombol.dataset.saring;
    document.querySelectorAll("[data-saring]").forEach((t) => t.setAttribute("aria-pressed", String(t === tombol)));
    document.querySelectorAll(".daftar li").forEach((li) => {
      const jenis = li.dataset.jenis;
      const cocok = saring === "semua"
        || (saring === "tunggal" && jenis === "tunggal")
        || (saring === "majemuk" && jenis.startsWith("majemuk"));
      li.hidden = !cocok;
    });
  });
});
