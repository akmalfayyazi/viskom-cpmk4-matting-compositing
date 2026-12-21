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
| `run_all.py` baris 1–140 | Membaca foto, menjalankan PyMatting, menempatkan objek, menghitung statistik Lab dan membuat komposit. |
| `run_all.py` baris 141–246 | Menyusun grid, zoom, metrik alpha dan komposit, grafik ablation, dan rekap suara. |
| `run_all.py` baris 247–356 | Menjalankan eksperimen, mengacak pilihan survei, serta menerima gambar dan mask untuk demo. |
| `anotasi.py` baris 1–106 | Memasangkan foto, menentukan titik kontur untuk trimap dan membuat perkiraan awal dua acuan alpha dari foto. |
| `anotasi.py` baris 107–176 | Membuat editor agar acuan alpha bisa dilukis sendiri tanpa melihat prediksi. |
| `requirements.txt` | Menetapkan versi paket yang dipakai saat pengujian. |
| `HIPOTESIS.md`, `LOGBOOK.md`, `README.md`, dan deklarasi ini | Menyusun dugaan sebelum eksperimen, merangkum kegiatan dari EXIF dan pengujian, menulis cara menjalankan kode, tabel hasil, dan uraian ablation. |

## Contoh saran AI yang kurang tepat

Versi awal fungsi `grid()` memasukkan latar 600 × 800 ke panel lokasi zoom 300 × 300. Saat grid botol diperiksa, meja tampak lebih lebar daripada di gambar latar pada baris atas. Kotak merah untuk area 200 × 200 juga terlihat seperti persegi panjang.

Perbaikan yang dilakukan bersama pengujian oleh Codex adalah menambah margin 100 piksel di kiri dan kanan latar sebelum diperkecil. Dengan begitu kanvas menjadi 800 × 800 dan proporsi asli tetap terjaga. Grid dibuat ulang dan bentuk kotak merah dicek lagi. Perubahan ini hanya memengaruhi tampilan panel lokasi.

## Kontribusi saya dan batas penggunaan

Saya menyediakan foto asli beserta frame pendamping, mengonfirmasi bahwa bagian tubuh yang terlihat adalah milik saya, dan memilih Google Form untuk survei. Foto wajib tidak dibuat dengan AI. Saat catatan ini dibuat, saya belum menulis ulang kode secara mandiri. Perbaikan teknis di atas dilakukan oleh Codex.

Dua kontur acuan awal hanya dipakai untuk menguji perhitungan. Anotasi manual, pengumpulan suara, analisis tiga kasus gagal, dan perbandingan hipotesis dengan hasil masih perlu saya kerjakan sendiri. Data simulasi untuk menguji pembacaan CSV tidak dipakai sebagai hasil survei.
