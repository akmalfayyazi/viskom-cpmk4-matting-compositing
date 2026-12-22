# Logbook CPMK 4

Mohammad Akmal Fayyazi · 5054241045

Tanggal pengambilan foto mengikuti EXIF iPhone 11. Eksperimen dimulai pada 21 Desember 2026.

| Tanggal | Kegiatan | Hasil singkat | Langkah berikutnya |
|---|---|---|---|
| 13 Des 2026 | Memotret botol, tas, sandal, sapu, dan beberapa latar di rumah. | Foto meja dengan botol (IMG_4032) dan tanpa botol (IMG_4033) diambil dengan selisih lima detik. | Melengkapi foto bertepi halus dan mencari latar dengan pencahayaan berbeda. |
| 15 Des 2026 | Memotret kain, keset, bangku teras, dan frame pendamping. | Bangku teras terkena matahari langsung. Beberapa frame pendamping diambil dua hari setelah foto utama. | Mencocokkan pasangan foto berdasarkan objek dan lokasi. |
| 21 Des 2026 | Membaca brief dan materi pertemuan 14–15, lalu menghitung penugasan NRP 045. | Mendapat Track M dengan closed-form matting, feathering, Poisson NORMAL_CLONE, dan harmonisasi Lab. Empat hipotesis dicatat di commit `3e97a07` sebelum eksperimen. | Menentukan objek, latar, dan foto acuan. |
| 21 Des 2026 | Menyusun data di `data/raw/` dan membuat trimap untuk lima objek. | Tersedia 10 foto utama, 10 frame pendamping, dan satu foto meja kosong. Semua berkas sesuai dengan sumbernya. | Menyelaraskan kedua foto meja dan menjalankan enam skenario komposit. |
| 21 Des 2026 | Menyelaraskan foto meja dengan empat titik dan menguji alpha blending serta Poisson sebelum dan sesudah harmonisasi Lab. | Setiap skenario menghasilkan empat variasi komposit. Foto botol asli di meja dipakai sebagai acuan pengukuran PSNR, SSIM, dan LPIPS. | Menguji pengaruh sigma Gaussian pada area sekitar botol. |
| 21 Des 2026 | Menjalankan ablation dengan sigma 0, 1, 3, dan 7 piksel serta memeriksa grid. | Tabel dan grafik ablation terbentuk. Foto penunjuk lokasi zoom tampak melebar karena dipaksa masuk ke panel persegi. | Menambahkan margin kiri dan kanan agar proporsi foto tetap sesuai. |
| 21 Des 2026 | Memeriksa ulang grid, mengulang eksperimen, dan menguji mode demo. | Proporsi gambar sudah sesuai. Pengujian ulang menghasilkan tabel dan gambar yang sama. Demo berhasil dengan trimap botol dan mask biner tas. | Membuat acuan alpha manual untuk dua crop berukuran 200 × 200 piksel. |
| 21 Des 2026 | Menganotasi tutup botol dan ujung serabut sapu secara manual, lalu menghitung ulang SAD dan MSE di area unknown. | Kedua acuan PNG sudah terbaca. SAD dan MSE botol sebesar 663,53 dan 0,0666. Untuk sapu, nilainya 2.967,29 dan 0,1881. | Menyiapkan survei dengan urutan metode yang diacak untuk tiap soal. |
| 22 Des 2026 | Mengubah tampilan Google Forms dari satu kolase per soal menjadi satu gambar untuk tiap pilihan A–D. | Enam soal wajib berisi total 24 gambar. Urutannya sesuai dengan `hasil/kunci.csv`. Satu respons yang masuk sebelum perubahan tetap tersimpan. | Menyesuaikan pembacaan CSV dengan judul soal Set 1 hingga Set 6. |
| 22 Des 2026 | Menguji pembacaan CSV dengan judul Set 1 hingga Set 6. | Hasil rekap data simulasi cocok dengan kunci metode. Data uji dipisahkan dari jawaban responden. | Menyusun perbandingan hipotesis berdasarkan tabel eksperimen. |
| 22 Des 2026 | Membandingkan empat dugaan awal dengan hasil pengukuran. | Pembahasan H1–H4 ditambahkan di bagian Catatan setelah eksperimen dalam [HIPOTESIS.md](HIPOTESIS.md). | Memeriksa gambar dan zoom untuk memilih tiga kasus gagal. |
| 22 Des 2026 | Menulis analisis botol di meja, kain, dan tas di teras. | Gambar, penyebab, dan usulan perbaikan dicatat di [FAILURE_ANALYSIS.md](FAILURE_ANALYSIS.md). | Memastikan jumlah responden mencapai minimal lima orang, lalu merekap suara asli dari Google Forms. |
| 22 Des 2026 | Mengunduh CSV Google Forms dan mencocokkan pilihan A–D dengan kunci metode tiap set. | Enam responden menjawab enam soal lengkap. Dari 36 suara, Alpha mendapat 31 (86,11%), Alpha + Lab mendapat 5 (13,89%), dan kedua variasi Poisson tidak mendapat suara. [Rekap per set](hasil/suara.csv) sudah diperiksa dengan CSV asli. | Menyiapkan tabel hasil survei untuk slide evaluasi kualitatif. |
