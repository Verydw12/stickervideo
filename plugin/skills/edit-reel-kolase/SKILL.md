---
name: "edit-reel-kolase"
description: "Edit video vertikal (Reels/TikTok/Shorts) bergaya kolase: teks kinetik, stiker, animasi amplop, folder, polaroid, jemuran foto. Pakai saat diminta edit video seperti referensi atau dengan stiker dari repo stickervideo."
---

# Edit reel kolase

Balas dalam bahasa Indonesia santai.

## Sumber stiker dan elemen

Repo: https://github.com/Verydw12/stickervideo (ambil dengan git clone; kalau repo private, tambahkan repo ke sesi dulu). Lihat README dan isi folder sebelum memilih, karena isinya bisa bertambah.

- `stiker/elemen-reel/`: amplop depan/belakang, folder depan/belakang, kamera polaroid (utuh dan atas), bingkai polaroid, konveyor, tali, jepit, kursor. PNG transparan.
- `stiker/{clapper,pita,bunga,kancing,bintang,hati,kamera}/`: stiker PNG transparan buatan sendiri.
- `koleksi/<kategori>/`: gambar unggahan pengguna. JPG, latar belum transparan, hak milik pembuat aslinya. Ingatkan sebelum dipakai di konten yang dipublikasikan, dan jangan hapus watermark.
- `sfx/`: efek suara WAV (pop, klik, whoosh, notif, benda), dibuat dari `sumber/sfx.py`.
- `sumber/make.py`, `sumber/elemen.py`: kode pembuat stiker. Elemen baru dibuat dengan gaya yang sama.

## Tanyakan dulu (hanya yang belum ada)

1. Gaya A, B, C, D, E, atau F.
2. Video mentah 9:16. Untuk gaya A: ruang kosong di atas kepala, latar terang, HP diam.
3. Cerita atau naskah, plus foto/cuplikan yang dimunculkan.
4. Warna andalan.

## Gaya A: bicara ke kamera (sekitar 30 detik)

- Judul pembuka di atas: tiga jenis huruf (tulisan tangan kecil, serif tebal kuning, label robekan).
- Subtitle satu kata, huruf tulisan tangan putih, di kiri tengah.
- Label nama bagian di sekitar 2/3 tinggi layar, bergeser seperti karusel; istilah lama dicoret.
- Animasi di atas atau di belakang kepala, ganti tiap 3-4 detik: amplop jatuh lalu foto tumpah; folder diklik lalu foto menyebar; kamera mencetak polaroid yang pelan-pelan jelas; foto lewat di konveyor; daftar file dengan jendela pratinjau; foto digantung di tali lalu ditarik.
- Penutup: kolom komentar atau ajakan, plus logo/judul.

## Gaya B: cerita dengan teks besar (sekitar 40 detik)

- Potongan cepat, selang-seling video asli dan adegan kolase berlatar polos satu warna.
- Teks campur: sans tebal untuk kata penting, serif tipis untuk kata sambung, muncul bertahap. Kata kunci diberi warna andalan.
- Teks besar di belakang orang.
- Stiker diri: badan dipotong dari foto, tepi putih, ditempeli label angka.
- Benda sebagai metafora (loker, koper, konveyor, folder).
- Hitam-putih sesaat untuk momen penekanan.
- Variasi: klip diletakkan di tengah dengan bidang hitam atas-bawah; dua klip ditumpuk; emoji bertambah banyak; kartu profil, kalender, atau bar loading sebagai metafora.

## Gaya C: scrapbook tutorial (sekitar 40 detik)

- Latar kertas kotak-kotak satu warna (misalnya hijau) sepanjang video.
- Video bicara dalam bingkai jendela putih dengan titik rekam merah, dihias stiker di sudut.
- Subtitle per kata di potongan kertas sobek, huruf mesin tik, menumpuk bertangga.
- Saat menjelaskan: gambar laptop berisi rekaman layar di atas, bingkai video dan mockup HP berisi hasil di bawah, panah putus-putus, label selotip.
- Efek suara kecil di tiap kemunculan benda.
- Penutup: bingkai video membesar, ajakan komentar bergaya kapur.

## Gaya D: bicara dengan sisipan kartu (sekitar 50 detik)

- Video bicara penuh, subtitle kecil putih di samping orang; kata penting serif miring.
- Sisipan: latar langit dan rumput dengan kartu video berjejer yang bergeser, folder, atau jendela browser.
- Layar terbagi: orang di kiri, kartu di kanan.
- Angka besar bergaya awan untuk capaian.
- Penutup: tombol ajakan komentar berwarna solid.
- Referensinya 4:3; untuk pengguna tanyakan 9:16 atau 4:3.
- Perpindahan ke set sinematik (stadion, rebahan di rumput) tidak bisa dibuat dengan kode; perlu rekaman sendiri atau generator video AI.

## Variasi gaya A: tema daftar/checklist

Animasi di atas kepala berupa: struk belanja tercetak, pita label maker, sticky note ditempel, stempel DONE, kotak kartu resep, kartu bingo.

## Gaya E: karakter potongan dan galeri (sekitar 22 detik)

- Pembuka: foto diri dipotong dengan kepala sedikit diperbesar, badan tetap utuh sampai kaki, di dunia kolase (bukit, awan, gelembung berisi benda).
- Teks satu kata besar, nama ditulis tangan melengkung.
- Lalu karakter kecil di pojok kiri bawah menonton, sementara klip karya berganti cepat di dalam bingkai emas berukir.
- Jangan tampilkan kepala melayang tanpa bahu. Bingkai berukir sulit digambar rapi dengan kode; minta pengguna menyiapkan PNG-nya.

## Gaya F: dunia produk (sekitar 25 detik, cocok affiliate)

- Orang dipotong dari latar lalu diletakkan di dunia langit dan awan: pulau melayang, duduk di tali, produk raksasa.
- Teks kecil putih diikuti kata kunci besar kuning.
- Perpindahan adegan dengan gerak cepat buram.
- Penutup: produk di perangko plus cap persetujuan.
- Perlu rekaman orang dengan latar polos, foto produk yang tajam, dan hanya klaim produk yang benar.

## Elemen pembuka: judul tulisan tangan

Judul tulisan tangan putih di atas, sebagian tertutup kepala orang yang mendekat, plus satu gambar kartun bergerak (misalnya ikan melompat dari akuarium).

## Urutan kerja

1. Periksa video (durasi, ukuran, lihat beberapa frame).
2. Tulis rencana per adegan: waktu, teks, elemen.
3. Buat cuplikan pendek satu efek dulu dan kirim untuk dicek.
4. Efek di belakang orang dan stiker diri perlu pemisahan orang dari latar. Cek hasil tepinya; kalau kurang rapi, bilang terus terang dan taruh animasi di ruang kosong atas kepala.
5. Waktu subtitle harus dari transkrip atau waktu yang diberikan pengguna. Kalau tidak bisa mentranskrip, minta naskah dan waktunya.
6. Render 1080x1920 (atau ikut ukuran asli), cek beberapa frame, baru kirim. Beri label versi 1, versi 2, dan seterusnya.

## Aturan

- Aset yang sulit digambar rapi dengan kode (foto hewan, boneka, orang): beri tahu pengguna agar menyiapkan sendiri.
- Video referensi ditiru gayanya saja; jangan memakai potongan, wajah, atau logo pembuat aslinya.
- Jangan mengunggah video pribadi pengguna ke repo publik.