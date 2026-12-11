# 1. Overview Sistem

BONGUS merupakan sistem pengelolaan kasbon yang dirancang untuk membantu pemilik dalam mengelola data pelanggan, mencatat transaksi kasbon, mencatat pembayaran, mengatur jatuh tempo, serta memantau laporan piutang.

Sistem ini memiliki dua jenis pengguna, yaitu Pemilik dan Pelanggan, yang memiliki hak akses dan fitur berbeda sesuai kebutuhan masing-masing.

Pemilik memiliki akses untuk mengelola seluruh aktivitas kasbon, sedangkan pelanggan dapat melihat informasi hutang, memantau jatuh tempo, melihat riwayat transaksi, dan mengajukan perpanjangan waktu pembayaran.

# 2. Gambaran Alur Sistem

Alur sistem BONGUS dimulai ketika pengguna membuka aplikasi dan masuk melalui halaman login dengan memasukkan username dan password. Sistem kemudian melakukan validasi terhadap data yang dimasukkan. Jika data tidak valid, sistem menampilkan pesan error. Jika valid, sistem akan memeriksa peran pengguna untuk menentukan hak akses.

## A. Alur Pemilik

Pemilik diarahkan menuju dashboard yang menyediakan beberapa fitur utama, yaitu:

- Kelola Pelanggan
- Catat Kasbon
- Catat Pembayaran
- Atur Jatuh Tempo
- Laporan

Pemilik dapat memilih menu sesuai kebutuhan. Pada pengelolaan pelanggan, pemilik dapat menambah atau mengubah data pelanggan. Pada pencatatan kasbon dan pembayaran, pemilik dapat memasukkan transaksi yang kemudian disimpan ke dalam sistem. Pemilik juga dapat mengatur tanggal jatuh tempo serta melihat laporan piutang.

## B. Alur Pelanggan

Pelanggan diarahkan menuju dashboard yang menyediakan fitur:

- Info Hutang
- Jatuh Tempo
- Riwayat
- Ajukan Perpanjangan

Pelanggan dapat melihat informasi hutang beserta detailnya, memeriksa tanggal jatuh tempo, dan melihat riwayat transaksi. Jika membutuhkan tambahan waktu pembayaran, pelanggan dapat mengakses menu pengajuan perpanjangan dan mengirimkan pengajuan melalui sistem.

## C. Alur Logout

Setelah selesai menggunakan aplikasi, pengguna dapat memilih menu logout. Sistem akan menampilkan konfirmasi keluar. Jika pengguna memilih tidak, pengguna akan kembali ke menu utama. Jika memilih ya, sesi pengguna akan berakhir dan proses sistem selesai.