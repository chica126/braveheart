# Unduh gambar dari braveheart.co.id ke folder images\ (sekali saja). Jalankan dari folder repo:
#   powershell -ExecutionPolicy Bypass -File download-images.ps1
$ErrorActionPreference = 'Continue'
New-Item -ItemType Directory -Force -Path images\doctors, images\packages, images\articles | Out-Null
$list = @(
  @("images\cathlab-saharjo.jpg", "https://braveheart.co.id/wp-content/uploads/2025/10/New-Advanced-Technology.jpg"),
  @("images\cardiac-rehab.jpg", "https://braveheart.co.id/wp-content/uploads/2025/12/Cardiac-Rehab-hero.jpg"),
  @("images\mics-cabg.jpg", "https://braveheart.co.id/wp-content/uploads/2025/06/MICS-CABG-illustration-e1749718807156-1024x663.jpg"),
  @("images\doctors\todung-silalahi.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/Dr.-dr-Todung-Silalahi-SpPD-KKV-scaled-rmy7cbfxmp7qc6vm3f4450b3u5y5qe1qwcqscx4zb4.jpg"),
  @("images\doctors\william-makdinata.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-William-Makdinata-Sp.BTKV-1-rsurdzpvwrwo8tzvbfir36pk0j9rznfv0g6z4tkpts.jpeg"),
  @("images\doctors\vienna-rossimarina.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Vienna-Rossimarina-Sp.JPK_-scaled-rmy7cbfxmp7qc6vm3f4450b3u5y5qe1qwcqscx4zb4.jpg"),
  @("images\doctors\winda-azwani.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Winda-Azwani-Sp.AK-tiny-rmy7cbfxmp7qc6vm3f4450b3u5y5qe1qwcqscx4zb4.jpg"),
  @("images\doctors\arindya-rezeki.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Arindya-Rezeki-Sp.JP_-scaled-rmy7cbfxmp7qc6vm3f4450b3u5y5qe1qwcqscx4zb4.jpg"),
  @("images\doctors\anas-alatas.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Anas-Alatas-SpAn-KAKV-1-rmy7cbfxmp7qc6vm3f4450b3u5y5qe1qwcqscx4zb4.jpg"),
  @("images\doctors\budi-rahmat.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/Dr.-dr.-Budi-Rahmat-SpBTKV-Subsp.JPKK_-1-rmy7cai3fv6g0kwz8wphkijn8s2sioy0k83avn6dhc.jpg"),
  @("images\doctors\lira-firiana.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Lira-Firiana-Sp.-JP-Subsp.-P.-R.-Kv.-K-rmy7cai3fv6g0kwz8wphkijn8s2sioy0k83avn6dhc.jpg"),
  @("images\doctors\anisa-rahmadhany.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr-anisa-rmy7cai3fv6g0kwz8wphkijn8s2sioy0k83avn6dhc.jpg"),
  @("images\doctors\ankri-hakam.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Ankri-Hakam-Sp.-BTKV-FIATCVS-rmyh8k9vu8vyjtetvepv5408ve270obfvlro88xh34.jpg"),
  @("images\doctors\pasati-lintangella.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Rr.-Pasati-Lintangella-Sp.BTKV_-rwiysxj377zy1wml94oszwgumlg61i5hlglmspmeo0.jpg"),
  @("images\doctors\markz-sinurat.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Markz-Roland-Mulia-Pargomgom-Sinurat-SpJP-K-FIHA-rwiysupkmpw332qoplgxaf6gufu2eeual2n6cvql6o.jpg"),
  @("images\doctors\kurniawan-prakoso.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Kurniawan-Prakoso-Sp-rmyh42ln6qqn2vxo3gu188syp4728qhlxdk5onl6tc.jpg"),
  @("images\doctors\jetty-sedyawan.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/Dr.-dr.-Jetty-SedyawanSp.-JP-K-FIHA-FAsCC_-rmyh3hx70dybzgrpg7w8pe0tmn0zje7iij7h4kfum8.jpg"),
  @("images\doctors\sarah-nursyirwan.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Sarah-Rafika-Nursyirwan-Sp-rmyh2z4f7p8lj9j0hzrpbirlqxln9g4vry5rj17q2o.jpg"),
  @("images\doctors\m-harris.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Muhammad-Haris-Sp.JPK-FIHA_-rmyh4jiqlrdsvv93co5bh4j9e1vo3acrzpawbmw3pc.jpg"),
  @("images\doctors\marulam-panggabean.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Marulam-M.-Panggabean-Sp.PD-Subsp.KV-Sp-rmyh562v5s8omicboxwd4yubnash80uc2syju9ynk0.jpg"),
  @("images\doctors\ismail-dilawar.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/Dr.-dr.-Ismail-Dilawar-Sp.BTKV-Subsp.-JD-K-rmyh7lhutdkcm8tcihoo2us6w4tm3vhdetmph0d1hc.jpg"),
  @("images\doctors\lies-dina-liastuti.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/Dr.-dr.-Lies-Dina-Liastuti-Sp.JP-Subsp.Eko_-rmyh71r8tutbufm0pr5i4hrif1iwm8b0c3xie76b40.jpg"),
  @("images\doctors\laurent-yuwono.jpg", "https://braveheart.co.id/wp-content/uploads/elementor/thumbs/dr.-Laurent-Febrillia-Yuwono-Sp.JP-FIHA-rmyh1qy0ahk4dlb6nyo8kbwxttne7o9hxvhxz11874.jpg"),
  @("images\packages\pkg-usg-vascular.jpg", "https://braveheart.co.id/wp-content/uploads/2026/02/USG-Screening-Vascular-768x432.jpeg"),
  @("images\packages\pkg-braveheart-screening.jpg", "https://braveheart.co.id/wp-content/uploads/2026/02/BraveHeart-Screening-768x432.jpeg"),
  @("images\packages\pkg-jantung-anak.jpg", "https://braveheart.co.id/wp-content/uploads/2026/02/Paket-Jantung-Anak-1920-x-1080-px-768x432.jpg"),
  @("images\packages\pkg-pre-participation.jpg", "https://braveheart.co.id/wp-content/uploads/2026/02/Pre-Participation-Screening-768x432.jpeg"),
  @("images\packages\pkg-healthy-heart.jpg", "https://braveheart.co.id/wp-content/uploads/2024/09/Medical-Check-Up-Healty-Heart-Package-Diamond-and-Platinum-768x432.jpeg"),
  @("images\packages\pkg-heart-vascular.jpg", "https://braveheart.co.id/wp-content/uploads/2024/09/Medical-Check-Up-Heart-dan-Vascular-Gold-and-Silver-768x432.jpeg"),
  @("images\packages\pkg-ablasi-af.jpg", "https://braveheart.co.id/wp-content/uploads/2026/02/Ablasi-Atrial-Fibrilasi-PFA-3D-Mapping-768x432.jpeg"),
  @("images\articles\art-ring-atau-bypass.jpg", "https://braveheart.co.id/wp-content/uploads/2025/12/ChatGPT-Image-Dec-30-2025-10_08_52-AM-1024x683.jpg"),
  @("images\articles\art-atrial-fibrilasi.jpg", "https://braveheart.co.id/wp-content/uploads/2026/01/ChatGPT-Image-Jan-2-2026-01_48_47-PM-1024x683.jpg"),
  @("images\articles\art-olahraga.jpg", "https://braveheart.co.id/wp-content/uploads/2026/08/masalah-jantung-bisa-terjadi-saat-berolahraga-1024x576.jpg"),
  @("images\articles\art-jantung-bocor.jpg", "https://braveheart.co.id/wp-content/uploads/2025/05/congenital-heart-disease-e1748587822591-1024x477.jpg"),
  @("images\articles\art-mics.jpg", "https://braveheart.co.id/wp-content/uploads/2025/12/minimally-invasive-cardiac-surgery-768x511-1.webp"),
  @("images\articles\art-8-tanda.jpg", "https://braveheart.co.id/wp-content/uploads/2025/07/nm-ten-signs-cardiologist_feature-1024x576.jpg")
)
foreach ($i in $list) {
  if ((Test-Path $i[0]) -and ((Get-Item $i[0]).Length -gt 0)) { Write-Host "skip $($i[0])"; continue }
  try { Invoke-WebRequest -Uri $i[1] -OutFile $i[0] -UseBasicParsing; Write-Host "ok   $($i[0])" } catch { Write-Host "GAGAL $($i[0])" }
}
