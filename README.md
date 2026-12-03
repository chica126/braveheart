# BraveHeart Cardiovascular Center — situs baru (GitHub Pages)

Tayang di https://chica126.github.io/braveheart/ (repo github.com/chica126/braveheart). Statis, booking tetap via WhatsApp (linktochat).

## Struktur
- `index.html` — beranda
- `layanan/` — 10 halaman layanan, dikelompokkan menjadi 3 kelompok
- `dokter/` — direktori dokter dengan filter lokasi/bidang + 22 halaman profil (jadwal, keahlian, pendidikan, riset)
- `artikel/` — hub artikel (cari + topik) + 67 artikel dan berita hasil migrasi dari braveheart.co.id
- `assets/css/site.css`, `assets/js/site.js` — gaya dan skrip bersama
- `sitemap.xml`, `robots.txt`, `llms.txt` (ringkasan situs untuk mesin jawaban AI), `redirect-map.csv` (URL lama ke URL baru)
- `tools/` — generator situs. Jangan edit HTML hasil build secara manual; ubah sumbernya lalu build ulang.

## Mengubah konten
| Yang diubah | File |
|---|---|
| Kelompok dan isi halaman layanan, data dokter (slug, bidang, lokasi, slug linktochat), kluster/ringkasan/FAQ/gambar artikel | `tools/content.py` |
| Beranda (urutan section, teks tetap) | `tools/home_tpl.html` |
| Paket check up, lokasi, FAQ beranda, penghargaan | `tools/build.py` (bagian HOME) |
| Header, footer, meta tag | `tools/layout.py` |

Lalu jalankan dari folder repo: `python3 tools/build.py`

## Mengambil ulang konten dari braveheart.co.id
```
powershell -ExecutionPolicy Bypass -File tools\fetch-source.ps1
python3 tools/parse_source.py
python3 tools/build.py
```
Folder `_source/` tidak ikut di-push (.gitignore).

## Gambar
`download-images.ps1` mengunduh gambar yang belum tersedia lokal (foto Unsplash pengganti gambar AI, banner calcium score). Sebelum diunduh, halaman memakai URL aslinya sebagai cadangan.

## Sebelum pindah ke domain utama
- Hapus `<meta name="robots" content="noindex, nofollow">` di `tools/layout.py`, ganti `BASE`, lalu build ulang.
- Pasang 301 redirect sesuai `redirect-map.csv`.
- Isi `legal.html` dengan teks resmi Legal.
