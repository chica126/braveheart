# Mengambil konten braveheart.co.id (artikel, dokter, layanan, berita, paket, gambar)
# ke folder _source\ untuk dimigrasikan ke situs baru. Hanya perlu dijalankan sekali.
# Jalankan dari folder repo (yang berisi index.html):
#   powershell -ExecutionPolicy Bypass -File tools\fetch-source.ps1
$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$base = 'https://braveheart.co.id'
$out = '_source'
New-Item -ItemType Directory -Force -Path $out, "$out\html", "$out\media" | Out-Null
$ua = @{ 'User-Agent' = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) BraveHeartMigration' }

function Fetch($url, $file) {
  if ((Test-Path $file) -and ((Get-Item $file).Length -gt 0)) { Write-Host "skip  $file"; return }
  try { Invoke-WebRequest -Uri $url -OutFile $file -UseBasicParsing -Headers $ua -TimeoutSec 60; Write-Host "ok    $file" }
  catch { Write-Host "GAGAL $url" }
}

# 1. Data REST API (JSON)
Fetch "$base/wp-json/wp/v2/posts?per_page=100&_embed=wp:featuredmedia,wp:term" "$out\posts.json"
Fetch "$base/wp-json/wp/v2/categories?per_page=100" "$out\categories.json"
Fetch "$base/wp-json/wp/v2/doctor?per_page=100&_embed=wp:featuredmedia" "$out\doctors.json"
Fetch "$base/wp-json/wp/v2/layanan?per_page=100&_embed=wp:featuredmedia" "$out\layanan.json"
Fetch "$base/wp-json/wp/v2/news?per_page=100&_embed=wp:featuredmedia" "$out\news.json"
Fetch "$base/wp-json/wp/v2/packages?per_page=100&_embed=wp:featuredmedia" "$out\packages.json"
Fetch "$base/wp-json/wp/v2/pages?per_page=100" "$out\pages.json"
for ($i = 1; $i -le 10; $i++) {
  Fetch "$base/wp-json/wp/v2/media?per_page=100&page=$i&_fields=id,date,slug,title,alt_text,source_url,mime_type,media_details" "$out\media-$i.json"
  if (-not (Test-Path "$out\media-$i.json")) { break }
}

# 2. Halaman HTML (profil dokter, layanan, halaman lain)
$paths = @(
  '/doctor/todung-silalahi-id/', '/doctor/william-makdinata-id/', '/doctor/vienna-rossimarina-id/', '/doctor/winda-azwani-id/',
  '/doctor/arindya-rezeki-id/', '/doctor/dr-anas-alatas-span-kakv-2/', '/doctor/budi-rahmat/', '/doctor/lira-firiana/',
  '/doctor/dr-anisa-rahmadhany/', '/doctor/dr-ankri-hakam-sp-btkv-fiatcvs/', '/doctor/pasati-lintangella-id/',
  '/doctor/markz-roland-mulia-pargomgom-sinurat-id/', '/doctor/dr-laurent-febrilia-yuwono-sp-jp-fiha/',
  '/doctor/dr-sarah-rafika-nursyirwan-sp-a-k/', '/doctor/dr-jetty-sedyawan-sp-jp/', '/doctor/dr-kurniawan-prakoso-spjp/',
  '/doctor/dr-m-harris-spjp-k/', '/doctor/dr-marulam-m-panggabean-sp-pd-subsp-kv-sp-jp/', '/doctor/dr-dr-ismail-dilawar-sp-btkv-subsp-jd-k/',
  '/doctor/dr-dr-lies-dina-liastuti-sp-jp-subsp-eko-k/', '/doctor/dr-dr-eka-ginanjar-mars-sp-pd-subsp-kv/',
  '/doctor/dr-baginda-asyraf-hasibuan-m-kedcardio-sp-jp/',
  '/layanan/cardiac-imaging-echocardiography/', '/layanan/arrhythmia-device-therapy/', '/layanan/peripheral-vascular-intervention/',
  '/layanan/structural-cardiac-intervention/', '/layanan/clinical-cardiology-services/', '/layanan/congenital-heart-surgery/',
  '/layanan/cardiac-rehabilitation-sport-cardiology/', '/layanan/pediatric-cardiology/', '/layanan/adult-cardiac-surgery/',
  '/layanan/high-quality-pci/', '/patient-care/', '/information-center/', '/our-technology/', '/room-facilities/',
  '/packages/', '/promotion/', '/aritmiacenter/', '/our-service/'
)
foreach ($p in $paths) {
  $name = ($p.Trim('/') -replace '/', '__')
  Fetch "$base$p" "$out\html\$name.html"
}

# 3. Gambar: gambar utama + gambar di dalam isi artikel, dokter, layanan, berita
function Grab($u) {
  if (-not $u) { return }
  $clean = ($u -split '\?')[0]
  if ($clean -notmatch 'braveheart\.co\.id/wp-content/uploads/') { return }
  $rel = ($clean -split 'wp-content/uploads/')[1] -replace '/', '__'
  Fetch $clean "$out\media\$rel"
}
foreach ($f in @('posts.json', 'doctors.json', 'layanan.json', 'news.json', 'packages.json')) {
  if (-not (Test-Path "$out\$f")) { continue }
  $items = Get-Content "$out\$f" -Raw -Encoding UTF8 | ConvertFrom-Json
  foreach ($it in $items) {
    if ($it._embedded -and $it._embedded.'wp:featuredmedia') { Grab $it._embedded.'wp:featuredmedia'[0].source_url }
    if ($it.content -and $it.content.rendered) {
      [regex]::Matches($it.content.rendered, 'https://braveheart\.co\.id/wp-content/uploads/[^"''\s\)]+\.(jpe?g|png|webp)') | ForEach-Object { Grab $_.Value }
    }
  }
}
Write-Host ""
Write-Host "Selesai. Beri tahu Claude bahwa folder _source sudah terisi."
