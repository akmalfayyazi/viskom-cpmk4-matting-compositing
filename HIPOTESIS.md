# Hipotesis sebelum eksperimen

21 Desember 2026 · 5054241045 · Track M

1. Untuk botol kuning di meja, saya memperkirakan alpha blending dengan feathering tipis punya SSIM lebih tinggi dan LPIPS lebih rendah daripada Poisson NORMAL_CLONE pada area sekitar botol. Warna botol cukup rata. Kalau yang dipertahankan terutama gradien, warna bagian dalamnya bisa ikut berubah mengikuti warna meja.
2. Saya menduga selisih rata-rata dan simpangan baku tiap kanal Lab antara objek dan latar mengecil setelah harmonisasi. Efeknya mestinya lebih terlihat saat objek dari dalam ruangan dipindah ke tempat yang kena matahari langsung. Kecocokan statistik warna belum tentu berarti hasilnya lebih disukai responden.
3. Untuk sapu, saya memperkirakan MSE alpha pada ujung serabut lebih besar daripada di sisi botol yang batasnya jelas. Warna serabut yang bercampur dengan latar lebih sulit dipisahkan di daerah unknown.
4. Di foto acuan botol, saya memperkirakan sigma Gaussian 1 piksel menghasilkan SSIM lokal tertinggi di antara 0, 1, 3, dan 7 piksel. Sedikit penghalusan bisa menyamarkan selisih tepi, sedangkan sigma besar menyebarkan transisi terlalu jauh.

## Catatan setelah eksperimen

1. **H1 sesuai.** Di sekitar botol, alpha blending punya SSIM lebih tinggi (0,6742 vs 0,6406) dan LPIPS lebih rendah (0,1112 vs 0,2204) dibanding Poisson.
2. **H2 sebagian sesuai.** Setelah harmonisasi, hampir semua selisih rata-rata dan simpangan baku Lab mengecil. Hanya selisih rata-rata L pada sandal yang naik dari 0,79 ke 2,34. Pada botol, penurunannya di teras juga tidak selalu lebih besar daripada di meja.
3. **H3 sesuai.** MSE alpha di ujung serabut sapu (0,1881) hampir tiga kali lipat dari tepi botol (0,0666). Serabutnya tipis dan bercampur dengan latar.
4. **H4 meleset.** Saya memperkirakan sigma 1 piksel (0,6742), tapi SSIM lokal tertinggi justru di sigma 3 piksel (0,6764).
