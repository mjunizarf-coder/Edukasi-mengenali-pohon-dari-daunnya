// =========================================================
// Kamus istilah daun.
// Dipakai di dua tempat: bagian "Kenali istilah daun" dan
// profil daun di kartu pohon. Kunci (tunggal, lanset, dst.)
// sama dengan isian "profil_daun" di data/pohon.json.
// =========================================================

const ISTILAH = {
  jenis: {
    judul: "Jenis daun",
    pilihan: {
      tunggal: {
        nama: "Tunggal",
        keterangan: "Satu tangkai hanya membawa satu helai daun.",
      },
      majemuk_menyirip: {
        nama: "Menyirip",
        keterangan: "Banyak anak daun tersusun di kiri dan kanan satu ibu tangkai, seperti sirip ikan.",
      },
      majemuk_menyirip_ganda: {
        nama: "Menyirip ganda",
        keterangan: "Ibu tangkai bercabang lagi, dan setiap cabang membawa deretan anak daun kecil.",
      },
      majemuk_menjari: {
        nama: "Menjari",
        keterangan: "Beberapa anak daun keluar dari satu titik di ujung tangkai, seperti jari tangan.",
      },
    },
  },
  bentuk: {
    judul: "Bentuk helai",
    pilihan: {
      lanset: {
        nama: "Lanset",
        keterangan: "Panjang dan sempit, paling lebar di dekat pangkal lalu meruncing ke ujung.",
      },
      jorong: {
        nama: "Jorong",
        keterangan: "Lonjong dengan bagian terlebar tepat di tengah daun.",
      },
      bulat_telur: {
        nama: "Bulat telur",
        keterangan: "Seperti telur, bagian terlebar berada di dekat pangkal daun.",
      },
      bulat_telur_terbalik: {
        nama: "Bulat telur terbalik",
        keterangan: "Bagian terlebar berada di dekat ujung, lalu menyempit ke arah tangkai.",
      },
      berlekuk_dua: {
        nama: "Berlekuk dua",
        keterangan: "Helai daun terbelah di ujung menjadi dua cuping, seperti sepasang sayap kupu-kupu.",
      },
      memanjang: {
        nama: "Memanjang",
        keterangan: "Panjang dengan kedua sisi hampir sejajar, ujung dan pangkalnya membulat.",
      },
    },
  },
  tepi: {
    judul: "Tepi daun",
    pilihan: {
      rata: {
        nama: "Rata",
        keterangan: "Tepi daun mulus tanpa lekukan.",
      },
      bergerigi: {
        nama: "Bergerigi",
        keterangan: "Tepi daun bertoreh kecil dan runcing seperti mata gergaji.",
      },
      bergelombang: {
        nama: "Bergelombang",
        keterangan: "Tepi daun naik turun seperti ombak.",
      },
    },
  },
};

// Nama istilah, contoh: namaIstilah("bentuk", "jorong") -> "Jorong"
function namaIstilah(kelompok, kunci) {
  return ((ISTILAH[kelompok] || {}).pilihan[kunci] || {}).nama || "";
}

// Gambar ikon dari static/ikon-daun.svg
function ikon(nama, kelas = "ikon") {
  return `<svg class="${kelas}" aria-hidden="true"><use href="/static/ikon-daun.svg#${nama}"></use></svg>`;
}

// Isi bagian "Kenali istilah daun"
function tampilkanKamus() {
  const wadah = document.getElementById("kamus");
  for (const kelompok of Object.values(ISTILAH)) {
    const daftar = Object.entries(kelompok.pilihan)
      .map(([kunci, isi]) => `
        <li>
          ${ikon(kunci)}
          <div>
            <strong>${isi.nama}</strong>
            <p>${isi.keterangan}</p>
          </div>
        </li>`)
      .join("");
    wadah.insertAdjacentHTML("beforeend", `
      <div class="kamus-kelompok">
        <h3>${kelompok.judul}</h3>
        <ul>${daftar}</ul>
      </div>`);
  }
}

tampilkanKamus();
