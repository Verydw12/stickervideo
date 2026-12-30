---
name: video-orbit-ootd
description: Membuat video vertikal affiliate/OOTD bergaya orbit (foto melengkung berputar, satu dipilih, di-zoom menjadi video). Pakai saat diminta "video orbit", "foto muter lalu dipilih", atau video OOTD untuk Shopee/TikTok affiliate.
---

# Video orbit OOTD

Balas dalam bahasa Indonesia santai.

## Kumpulkan bahan

- 1 foto utama (diam di tengah) dan sekitar 7 foto OOTD lain.
- 2 sampai 4 video OOTD 9:16. Video pertama minimal 6 detik; isinya tampil di kartu terpilih.
- Nama produk, fitur, atau harga hanya dari pengguna. Label hanya menyebut yang terlihat.

## Kerjakan

1. Lihat semua foto dan video (lembar kontak) sebelum memilih potongan.
2. Salin `references/contoh-config.json`, isi jalur file, `fokus` [x, y, tinggi] dalam pecahan 0-1.
3. Cek gambar dulu: `python3 scripts/orbit.py config.json --stills 1.4,3.3,6,12`.
   Pastikan teks tidak menutup wajah.
4. Render: `python3 scripts/orbit.py config.json OOTD_versi_1.mp4`. Versi berikutnya: versi 2, dan seterusnya.
5. Cek beberapa frame hasil akhir, baru kirim.

## Pelajaran dari revisi

- Zoom harus menyambung ke video; hindari kilatan putih dan crossfade bayangan.
- Warna clean dan terang, tetapi warna produk tetap jujur.
- Jangan menggambar tangan dengan kode; minta rekaman tangan asli bila perlu.
- Musik: isi `"musik"` di config dengan file yang bebas dipakai, atau tambahkan lagu di aplikasi saat unggah.
- Jangan mengunggah video atau foto pribadi pengguna ke repo publik.

Contoh gaya lain: `references/gaya-referensi.md`.
