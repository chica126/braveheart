# BraveHeart Cardiovascular Center — revamp (GitHub Pages)

Versi baru beranda braveheart.co.id. Statis, tanpa build step. Booking tetap via WhatsApp (linktochat).

## Isi folder
- `index.html` — beranda (CSS dan JS inline)
- `404.html`, `legal.html` — halaman 404 dan placeholder kebijakan privasi / syarat
- `images/` — logo, ikon, award, logo asuransi, foto luar kota (disalin dari repo `pci`)
- `download-images.ps1` / `download-images.sh` — unduh foto dokter, paket, artikel dari braveheart.co.id ke `images/`
- `image-manifest.csv` — sumber asli tiap gambar yang diunduh

## Cara pakai
1. Dari folder ini, jalankan sekali:
   - Windows: `powershell -ExecutionPolicy Bypass -File download-images.ps1`
   - macOS / Linux / Git Bash: `bash download-images.sh`
   Sebelum diunduh pun halaman tetap tampil: setiap gambar otomatis memakai URL braveheart.co.id sebagai cadangan.
2. Buat repo `braveheart` di GitHub, push isi folder ini, aktifkan Pages (branch `main`, root).
   URL: https://chica126.github.io/braveheart/ (repo github.com/chica126/braveheart).

## Sebelum pindah ke domain utama
- Hapus `<meta name="robots" content="noindex, nofollow">` di index.html (sengaja dipasang agar versi GitHub tidak bersaing dengan braveheart.co.id).
- Isi `legal.html` dengan teks resmi Legal.
- Pasang GA4 / Meta Pixel bila perlu, lalu tambahkan cookie consent.

## Mengubah konten
- Dokter: cari `class="doc reveal-item"` di index.html. `data-loc` (saharjo antasari taman-mini depok tangerang) dan `data-group` (kardiologi bedah anak) mengatur filter.
- Link WhatsApp: tombol dengan `data-lc="slug"` otomatis diarahkan ke `app.linktochat.id/api/pr/<slug>` (atribusi lead sama seperti situs lama). Tanpa `data-lc` = link WhatsApp langsung.
