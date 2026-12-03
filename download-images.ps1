# Unduh gambar yang belum ada di folder images\ (aman dijalankan ulang).
#   powershell -ExecutionPolicy Bypass -File download-images.ps1
$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
New-Item -ItemType Directory -Force -Path images\doctors, images\packages, images\articles | Out-Null
$list = @(
  @("images\articles\mengapa-masalah-jantung-bisa-terjadi-saat-berolahraga.jpg", "https://images.unsplash.com/photo-1607962837359-5e7e89f86776?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\atrial-fibrilasi-gangguan-irama-jantung-yang-sering-tidak-disadari.jpg", "https://images.unsplash.com/photo-1513224502586-d1e602410265?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\pasang-ring-jantung-atau-bypass.jpg", "https://images.unsplash.com/photo-1579684453423-f84349ef60b0?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\cek-calcium-score-deteksi-dini-untuk-tenang-dan-terlindungi.jpg", "https://images.unsplash.com/photo-1758206523830-a5b8afb372a6?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\pemeriksaan-genomik-rahasia-pencegahan-penyakit-jantung.jpg", "https://images.unsplash.com/photo-1606206591513-adbfbdd7a177?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\enzim-jantung-marker-penting-penanda-kerusakan-sel-jantung.jpg", "https://images.unsplash.com/photo-1615461066159-fea0960485d5?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\benarkah-sakit-jantung-bisa-menyebabkan-stroke.jpg", "https://images.unsplash.com/photo-1758691462668-046fd85ceac9?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\gagal-jantung-mengapa-terjadi-dan-bagaimana-penanganannya.jpg", "https://images.unsplash.com/photo-1765222385397-6c2ea556086f?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\pemulihan-pasca-pci-kapan-pasien-boleh-beraktivitas-lagi.jpg", "https://images.unsplash.com/photo-1765222385062-11262da1ff2e?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\ablasi-pada-atrial-fibrilasi-af-what-who-and-when.jpg", "https://images.unsplash.com/photo-1682706841281-f723c5bfcd83?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\persiapan-pasang-ring-jantung.jpg", "https://images.unsplash.com/photo-1758691462863-9e1b8a863140?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\penyakit-jantung-koroner.jpg", "https://images.unsplash.com/photo-1618939304347-e91b1f33d2ab?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\apakah-diabetes-diam-diam-menyebabkan-penyakit-jantung-koroner.jpg", "https://images.unsplash.com/photo-1683727186226-910f31a9da45?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\menambal-pembuluh-besayang-robek-dengan-evar-atau-tevar.jpg", "https://images.unsplash.com/photo-1551601651-2a8555f1a136?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\prosedur-pemasangan-ring-jantung-lebih-cepat-dengan-pemulihan-hanya-1-hari-fast-track-pci.jpg", "https://images.unsplash.com/photo-1504813184591-01572f98c85f?w=1400&q=75&auto=format&fit=crop"),
  @("images\articles\minimally-invasive-cardiac-surgery-dapat-dilakukan-di-braveheart-cardiovascular-center.jpg", "https://images.unsplash.com/photo-1758038807167-917c95cc0864?w=1400&q=75&auto=format&fit=crop"),
  @("images\packages\pkg-calcium-score.webp", "https://brawijayahospital.com/api/proxy?service=internal&path=assets/1739f29f-944c-4c57-a553-342ad2893593&format=webp&width=1200")
)
foreach ($i in $list) {
  if ((Test-Path $i[0]) -and ((Get-Item $i[0]).Length -gt 0)) { Write-Host "skip $($i[0])"; continue }
  try { Invoke-WebRequest -Uri $i[1] -OutFile $i[0] -UseBasicParsing; Write-Host "ok   $($i[0])" } catch { Write-Host "GAGAL $($i[0])" }
}
