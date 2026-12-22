# Analisis tiga kasus gagal

## 1. Botol di meja — Poisson

Warna kuning botol hampir hilang dan tutupnya jadi kecokelatan. Menurut saya, karena Poisson mempertahankan gradien, bagian botol yang warnanya rata jadi mudah mengikuti warna meja. Untuk kasus ini saya lebih memilih alpha blending karena warna botol lebih mirip foto acuan.

![Botol di meja dan detail tutupnya](hasil/grid/botol_meja.png)

## 2. Kain — Alpha + Lab

Setelah harmonisasi, kain merah muda jadi keabu-abuan. Kemungkinan warna kain terlalu mengikuti warna meja karena rata-rata dan simpangan baku tiap kanal Lab disesuaikan dengan latar. Saya akan coba menyesuaikan kanal L saja supaya warna asli kain tetap terjaga.

![Kain dan detail lipatannya](hasil/grid/kain.png)

## 3. Tas di teras — Alpha

Tas terlihat agak melayang. Saat diperbesar, bagian bawah tas langsung bertemu permukaan bangku tanpa bayangan, padahal matahari cukup terik. Alpha blending hanya menempelkan objek, jadi saya akan coba menambahkan bayangan tipis di bawah tas mengikuti arah cahaya di teras.

![Tas di teras dan detail bagian bawahnya](hasil/grid/tas_teras.png)
