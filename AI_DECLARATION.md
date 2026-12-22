# Deklarasi penggunaan AI

Mohammad Akmal Fayyazi · 5054241045 · Visi Komputer CPMK 4

Saya menggunakan OpenAI Codex (GPT-6) untuk membaca ketentuan tugas, mencocokkan metode dengan NRP, menyusun hipotesis awal, menulis dan menguji kode, serta menyiapkan dokumentasi.

## Prompt utama

> Kerjakan tugas Visi Komputer CPMK 4 sesuai ketentuan untuk NRP 5054241045. Baca instruksi tugas dan pelajari materi PPT dosen di folder brief sebagai acuan implementasi. Gunakan foto yang tersedia di folder dataset.
>
> Pastikan kode dapat dijalankan, hasilnya sesuai ketentuan tugas, dan dokumentasi menggunakan bahasa mahasiswa yang natural. Jangan membuat file tambahan yang tidak diperlukan.

## Bagian yang dibantu AI

| Bagian | Bantuan AI |
|---|---|
| `run_all.py` baris 1–197 | Menyiapkan pasangan foto dan trimap, membaca foto, menjalankan PyMatting, menempatkan objek, menghitung statistik Lab dan membuat komposit. |
| `run_all.py` baris 198–305 | Menyusun grid, zoom, metrik alpha dan komposit, grafik ablation, dan rekap suara. |
| `run_all.py` baris 306–412 | Menjalankan eksperimen, mengacak urutan metode dan menyimpan 24 gambar pilihan, serta menerima gambar dan mask untuk demo. |
| Persiapan anotasi sebelum eksperimen | Membantu membuat editor untuk menggambar acuan manual dan kontur perkiraan untuk pengujian awal. Versi sekarang langsung membaca dua PNG manual. |
| `requirements.txt` | Menetapkan versi paket yang dipakai saat pengujian. |
| Google Forms dan kerangka analisis | Membantu menyusun petunjuk, memasang gambar A–D, dan menyiapkan kerangka isian beserta tabel metrik untuk analisis. |
| Bagian hipotesis awal di `HIPOTESIS.md`, `LOGBOOK.md`, `README.md`, dan deklarasi ini | Menyusun dugaan sebelum eksperimen, merangkum kegiatan dari EXIF dan pengujian, menulis cara menjalankan kode, tabel hasil, dan uraian ablation. |

## Contoh saran AI yang kurang tepat

Versi awal fungsi `grid()` memasukkan latar 600 × 800 ke panel lokasi zoom 300 × 300. Saat grid botol diperiksa, meja tampak lebih lebar daripada di gambar latar pada baris atas. Kotak merah untuk area 200 × 200 juga terlihat seperti persegi panjang.

Codex memperbaiki fungsi tersebut dengan menambahkan margin 100 piksel di kiri dan kanan latar sebelum diperkecil. Dengan begitu kanvas menjadi 800 × 800 dan proporsi asli tetap terjaga. Grid dibuat ulang dan bentuk kotak merah dicek lagi. Perubahan ini hanya memengaruhi tampilan panel lokasi.

## Kontribusi saya dan batas penggunaan

Saya memotret objek, latar, dan frame pendamping di lingkungan pribadi. Saya menggambar sendiri acuan alpha untuk tutup botol dan ujung sapu dengan editor anotasi. Kedua file PNG tersebut dipakai dalam evaluasi akhir. Kontur perkiraan dari AI hanya dipakai saat pengujian awal.

Saya meminta agar setiap pilihan di Google Forms menampilkan gambarnya sendiri supaya responden bisa langsung memilih hasil yang mereka nilai paling realistis. Codex membantu mengubah tampilan formulir dan menyesuaikan kode rekap. Data simulasi hanya digunakan untuk menguji pembacaan CSV.

Saya menggunakan kerangka isian dari Codex untuk menata pembahasan. Saya menulis sendiri perbandingan empat hipotesis dengan hasil di [HIPOTESIS.md](HIPOTESIS.md) serta analisis tiga kasus gagal di [FAILURE_ANALYSIS.md](FAILURE_ANALYSIS.md).
