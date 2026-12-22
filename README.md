# Memindahkan objek ke latar baru

**Mohammad Akmal Fayyazi · 5054241045 · EA234503 Visi Komputer · CPMK 4**

Saya memakai botol kuning sebagai contoh utama karena ada dua foto meja yang diambil dengan selisih lima detik. Di foto pertama, botolnya benar-benar ada di meja. Di foto kedua, botol sudah diangkat. Dengan begitu saya bisa menempelkan botol dari foto lain ke meja kosong lalu membandingkannya dengan foto pertama.

## Penugasan NRP

| Digit | Hitungan | Metode |
|---|---|---|
| D1 = 5 | Ganjil | Track M, image matting dan compositing |
| D2 = 4 | 4 mod 3 = 1 | Feathering dibandingkan dengan Poisson `cv2.NORMAL_CLONE` |
| D3 = 0 | 0 mod 2 = 0 | Closed-form matting dengan trimap buatan sendiri |

Kedua metode blending diuji sebelum dan sesudah harmonisasi warna di ruang Lab.

## Menjalankan eksperimen

Saya menguji kode di macOS Apple Silicon dengan Python 3.13.0. Dari folder utama repo, siapkan environment sekali saja.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Untuk mengulang eksperimen, jalankan perintah berikut. Program membaca foto dari `data/raw/` dan dua anotasi manual dari `data/`. Rekap survei otomatis membaca `data/respons.csv`.

```bash
python run_all.py
```

Pada pemakaian pertama, LPIPS mengunduh bobot SqueezeNet lewat torchvision ke cache PyTorch. Jalankan sekali saat ada internet. Proses pertama juga perlu waktu untuk kompilasi PyMatting. Seed yang dipakai 45. Semua keluaran eksperimen masuk ke `hasil/`. Gunakan `--out` untuk menyimpan percobaan lain secara terpisah.

## Demo dengan input baru

Contoh ini bisa langsung dijalankan setelah eksperimen pertama.

```bash
python run_all.py --image data/raw/foto/IMG_4025.jpg --mask hasil/trimap/4025.png --trimap --background data/raw/latar/IMG_4033.JPG --box 330 471 128 290 --sigma 3
```

Untuk input dosen, ganti path citra dan mask. Latar bawaan adalah teras. Mode demo tidak memuat LPIPS dan tidak memerlukan foto acuan.

```bash
python run_all.py --image objek.jpg --mask mask.png --background latar.jpg --radius 6 --sigma 1
```

- Mask biner memakai putih untuk objek dan hitam untuk latar. `--radius` mengatur lebar pita di tiap sisi tepi. Jika objek tipis ikut hilang saat erosi, kecilkan radius.
- Untuk trimap, gunakan 0, 128, 255 dan tambahkan `--trimap`. Nilai abu-abu menandai area yang perlu dicari alphanya. Radius hanya dipakai untuk mask biner.
- `--sigma 0` menggunakan alpha langsung. Makin besar sigma, makin lebar transisi pada tepi. Parameter ini hanya memengaruhi dua hasil alpha blending.
- Foto dan latar diperkecil secara proporsional sampai sisi terpanjang maksimal 1.000 piksel. Pastikan orientasi mask mengikuti foto yang sudah tegak. `--box X Y W H` mengatur sudut kiri atas, lebar, dan tinggi objek pada latar setelah resize. Jika dilewati, objek ditempatkan di tengah.
- Buka `demo/perbandingan.png` untuk melihat keempat hasil sekaligus. Folder yang sama berisi trimap, alpha, empat PNG ukuran penuh, dan tabel Lab.

## Foto dan izin

Semua foto berasal dari lingkungan pribadi saya. Bagian tubuh yang terlihat di foto utama maupun frame pendamping adalah milik saya sendiri. Tidak ada orang lain yang perlu dimintai izin. Foto asli disimpan tanpa kompresi ulang. EXIF termasuk informasi lokasi masih utuh, jadi akses ke data asli sebaiknya dibatasi untuk keperluan penilaian.

Nomor di tabel mengikuti nama file kamera. Foto utama ada di `data/raw/foto/` dan bukti lokasinya di `data/raw/pendamping/`. Kolase pasangan dibuat di `hasil/pasangan.jpg`.

| Foto | Pendamping | Peran |
|---|---|---|
| 4025 | 4026 | Botol di karpet, sumber objek |
| 4027 | 4028 | Tas hitam, sumber objek |
| 4030 | 4031 | Sandal, sumber objek |
| 4032 | 4069 | Botol asli di meja, acuan komposit |
| 4034 | 4060 | Meja dapur, latar kain |
| 4036 | 4066 | Sapu, tepi serabut halus |
| 4038 | 4059 | Meja marmer, latar sapu |
| 4061 | 4062 | Bangku teras yang terkena matahari, latar botol dan tas dari dalam ruangan |
| 4064 | 4065 | Kain dengan serat halus |
| 4067 | 4068 | Keset biru, latar sandal |

Ada satu latar tambahan di `data/raw/latar/IMG_4033.JPG`, yaitu meja kosong untuk pasangan acuan 4032. Latar ini tidak dihitung dalam sepuluh foto utama.

Kertas yang terbaca memuat tiga digit terakhir NRP, yaitu 045. Di beberapa frame tulisannya samar. Foto 4032, 4034, 4036, dan 4038 diambil 13 Desember, sedangkan frame pendampingnya diambil 15 Desember. Pada beberapa frame tanggal 15, kertas masih bertuliskan 13 Desember. Penanda dan metadata dibiarkan apa adanya.

## Dari trimap ke komposit

1. Foto dibaca mengikuti orientasi EXIF, lalu diubah ke 600 × 800 piksel. Di `run_all.py`, kontur ditentukan dari posisi objek pada foto. Erosi memberi daerah pasti objek dan dilasi menentukan batas luar pita unknown. Ada coretan tambahan pada gagang sapu.
2. `ekstrak()` di `run_all.py` menghitung alpha dengan `estimate_alpha_cf` dari PyMatting. Setelah itu `estimate_foreground_ml` memperkirakan warna objek di piksel yang bercampur dengan latar lama.
3. `tempatkan()` mengatur ukuran dan posisi objek. Warna dari piksel objek terdekat diperpanjang ke luar kontur agar feathering tidak mengambil warna hitam dari kanvas kosong.
4. `feather()` menghitung **C = αF + (1 − α)B** dengan alpha yang dihaluskan Gaussian. `poisson()` memakai mask α ≥ 0,5 dan `NORMAL_CLONE` untuk memadukan gradien sumber dengan kondisi batas di latar.
5. `harmonisasi()` mengubah setiap kanal Lab dengan rumus **(F − μF) × σB / max(σF, 10⁻⁶) + μB**. Statistik objek diambil dari α ≥ 0,95 dan latar dari α ≤ 0,01. Setelah kembali ke RGB, warna diukur lagi dalam Lab. Kedua metode blending kemudian dijalankan dengan warna baru.

## Membaca hasil

| Lokasi di `hasil/` | Isi |
|---|---|
| `trimap/`, `alpha/` | Input dan hasil matting untuk lima objek |
| `grid/` | Enam perbandingan lengkap dengan zoom area 200 × 200. Acuan fisik tersedia pada botol di meja |
| `crop_4025.png`, `crop_4036.png`, `alpha.csv` | Foto, trimap, prediksi, acuan alpha, error, SAD dan MSE pada piksel unknown |
| `lab.csv` | Mean, simpangan baku, dan selisih absolut FG dengan BG per kanal, sebelum dan sesudah harmonisasi |
| `komposit.csv` | PSNR, SSIM dan LPIPS untuk foto penuh dan area sekitar botol |
| `ablation.csv`, `ablation.png` | Perubahan metrik lokal saat sigma Gaussian diubah |
| `survei/`, `kunci.csv` | 24 gambar pilihan untuk enam set, enam kolase untuk pengecekan, dan kunci urutan metode |

### Acuan alpha

Crop tutup botol dimulai di (240, 325) dan crop ujung sapu di (380, 345). SAD adalah jumlah selisih absolut alpha pada skala 0 sampai 1. Kolom SAD_per_1000 membaginya dengan 1.000. MSE adalah rata-rata kuadrat selisih. Keduanya hanya dihitung pada area abu-abu trimap.

Saya menggambar dua acuan alpha berukuran 200 × 200 piksel dari foto asli. Kedua baris di [hasil evaluasi](hasil/alpha.csv) bertanda `PNG`, artinya program memakai anotasi manual untuk menghitung selisih dengan prediksi.

| Crop | Acuan manual | Piksel unknown | SAD | MSE |
|---|---|---:|---:|---:|
| [Tutup botol](hasil/crop_4025.png) | [4025](data/alpha_4025.png) | 6.312 | 663,53 | 0,0666 |
| [Ujung sapu](hasil/crop_4036.png) | [4036](data/alpha_4036.png) | 9.211 | 2.967,29 | 0,1881 |

Kedua PNG acuan wajib tersedia di folder `data/`. Program membacanya langsung tanpa membuka editor.

### Botol di meja

Empat titik yang terlihat di kedua foto dipakai untuk menyelaraskan perspektif meja 4033 ke 4032. Posisi objek disetel berdasarkan foto acuan. Perbedaan sudut kamera, bayangan, dan pencahayaan masih ikut terukur. Hanya skenario ini yang punya foto acuan fisik. Tabel berikut memakai area x = 228–389 dan y = 335–639, dengan sigma 1 piksel.

| Metode | PSNR (dB) ↑ | SSIM ↑ | LPIPS ↓ |
|---|---:|---:|---:|
| Alpha | 19,903 | 0,6742 | 0,1112 |
| Poisson | 17,515 | 0,6406 | 0,2204 |
| Alpha + Lab | 16,613 | 0,6364 | 0,1658 |
| Poisson + Lab | 17,436 | 0,6241 | 0,2276 |

### Ablation feathering

Saya mengubah sigma saja pada alpha blending tanpa harmonisasi. Foto, matte, posisi, dan area pengukuran tetap sama.

| Sigma (px) | PSNR (dB) | SSIM | LPIPS |
|---:|---:|---:|---:|
| 0 | 19,856 | 0,6700 | 0,0938 |
| 1 | 19,903 | 0,6742 | 0,1112 |
| 3 | 19,964 | 0,6764 | 0,1503 |
| 7 | 19,971 | 0,6703 | 0,1842 |

Dari sigma 3 ke 7, kenaikan PSNR hanya sekitar 0,007 dB, sementara SSIM turun dan LPIPS naik. Penghalusan yang lebih lebar bisa mengurangi selisih piksel akibat sedikit pergeseran posisi, tetapi juga mengurangi detail tepi. Karena itu, membaca PSNR saja kurang cukup untuk menilai ketajaman batas botol.

## Survei realisme

Google Forms memuat enam pertanyaan wajib. Responden memilih satu dari empat gambar A–D yang terlihat paling realistis. Program mengacak urutan metode untuk setiap set dengan seed 45 dan menyimpan pemetaannya di [kunci survei](hasil/kunci.csv).

Enam responden menjawab seluruh pertanyaan. Setiap orang memberikan satu suara per set, sehingga ada **36 suara**. Berikut [rekap per metode](hasil/suara.csv).

| Set | Objek dan latar | Alpha | Alpha + Lab | Poisson | Poisson + Lab |
|---|---|---:|---:|---:|---:|
| 1 | [Botol di meja](hasil/survei/botol_meja/) | 5 | 1 | 0 | 0 |
| 2 | [Botol di teras](hasil/survei/botol_teras/) | 5 | 1 | 0 | 0 |
| 3 | [Tas di teras](hasil/survei/tas_teras/) | 6 | 0 | 0 | 0 |
| 4 | [Sapu di depan meja marmer](hasil/survei/sapu/) | 6 | 0 | 0 | 0 |
| 5 | [Kain di meja dapur](hasil/survei/kain/) | 4 | 2 | 0 | 0 |
| 6 | [Sandal di keset](hasil/survei/sandal/) | 5 | 1 | 0 | 0 |
| | **Total suara** | **31** | **5** | **0** | **0** |
| | **Persentase** | **86,11%** | **13,89%** | **0%** | **0%** |

Alpha blending tanpa harmonisasi mendapat suara terbanyak di keenam set. Semua responden memilihnya pada gambar tas dan sapu. Pilihan paling beragam ada pada gambar kain, dengan empat suara untuk Alpha dan dua untuk Alpha + Lab.

Satu respons masuk saat gambar masih ditampilkan dalam kolase. Setelah tampilan diubah menjadi satu gambar per pilihan, urutan A–D tetap sama. Hasil ini menggambarkan preferensi enam responden pada gambar yang diuji.

### Membuat ulang rekap

Jalankan `python run_all.py` untuk membuat ulang seluruh folder `hasil/`, termasuk [rekap suara](hasil/suara.csv). Program membaca jawaban dari `data/respons.csv` dan mengabaikan kolom waktu. Untuk memakai berkas lain, jalankan `python run_all.py --responses path/ke/respons.csv`.

## Analisis dan catatan pengerjaan

- [Hipotesis dan hasil eksperimen](HIPOTESIS.md) memuat empat dugaan awal dan pembahasannya setelah pengujian.
- [Analisis tiga kasus gagal](FAILURE_ANALYSIS.md) membahas botol di meja, kain, dan tas di teras, lengkap dengan gambar dan zoom.
- [Logbook](LOGBOOK.md) mencatat proses pengerjaan. [Deklarasi AI](AI_DECLARATION.md) menjelaskan bagian yang dibantu AI dan contoh koreksinya.

## Acuan

- Anny Yuniarti, EA234503 Visi Komputer, *Tugas CPMK 4* dan materi pertemuan 14 *Image Matting and Compositing*, khususnya slide 7, 10, 17–23 dan 26. Materi pertemuan 15 membahas inpainting untuk Track I.
- Levin, Lischinski, dan Weiss (2008), *A Closed-Form Solution to Natural Image Matting*.
- Pérez, Gangnet, dan Blake (2003), *Poisson Image Editing*.
- Zhang dkk. (2018), *The Unreasonable Effectiveness of Deep Features as a Perceptual Metric*.
