# 03 - Use Case

## 1. Overview Sistem

BONGUS adalah aplikasi pengelolaan kasbon untuk Toko Bagus Jaya. Pemilik Toko dapat mencatat kasbon, pembayaran, dan jatuh tempo pelanggan. Pelanggan dapat memantau hutang, sisa hutang, dan riwayat transaksi, serta mengajukan perpanjangan jatuh tempo.

## 2. Actor

| Actor | Keterangan |
|---|---|
| Pemilik Toko | Mengelola pelanggan, kasbon, pembayaran, jatuh tempo, perpanjangan, dan laporan. |
| Pelanggan | Melihat hutang dan riwayat milik sendiri, serta mengajukan perpanjangan. |


## 4. Use Case Table

| ID | Nama | Actor | Requirement | Step | Wrong Input / Alternatif | Hasil |
|---|---|---|---|---|---|---|
| UC-01 | Login | Pemilik Toko, Pelanggan | FR-01, NFR-02 | 1. Buka menu Login<br>2. Isi username & password<br>3. Pilih Login | Kolom kosong → "Data wajib diisi"<br>Username/password salah → "Username atau password salah" | Masuk ke dashboard sesuai peran |
| UC-02 | Logout | Pemilik Toko, Pelanggan | FR-01 | 1. Pilih Logout<br>2. Konfirmasi | Batal → tetap di menu saat ini | Sesi berakhir, kembali ke Login |
| UC-03 | Kelola Data Pelanggan | Pemilik Toko | FR-02, NFR-02 | 1. Buka menu Pelanggan<br>2. Pilih tambah / lihat / ubah / hapus<br>3. Tambah/ubah: isi nama, no. HP, username, password<br>4. Simpan | Nama/No. HP/username/password kosong → "Data wajib diisi"<br>No. HP atau username sudah ada → "Data sudah terdaftar"<br>Pelanggan tidak ada → "Pelanggan tidak ditemukan"<br>Hapus pelanggan yang masih berhutang → "Pelanggan masih memiliki hutang" | Data pelanggan dan akun login tersimpan (password disimpan sebagai hash) |
| UC-04 | Lihat Dashboard | Pemilik Toko | FR-03, FR-11 | 1. Login sebagai Pemilik Toko<br>2. Buka Dashboard<br>3. Sistem menampilkan status hutang (UC-13) | Data kosong → semua angka tampil 0 | Total piutang, jumlah pelanggan, hutang belum lunas, pelanggan terlambat |
| UC-05 | Catat Kasbon | Pemilik Toko | FR-04, FR-06, FR-12 | 1. Pilih pelanggan<br>2. Sistem cek pembatasan kasbon (UC-14)<br>3. Isi nominal, keterangan, jatuh tempo<br>4. Simpan<br>5. Sistem hitung sisa hutang (UC-15) | Pelanggan belum dipilih → "Pilih pelanggan terlebih dahulu"<br>Ada hutang terlambat → "Pelanggan memiliki hutang terlambat"<br>Nominal ≤ 0 / huruf → "Nominal harus angka lebih dari 0"<br>Jatuh tempo kosong / sebelum hari ini → "Tanggal jatuh tempo tidak valid" | Kasbon tercatat, hutang bertambah |
| UC-06 | Catat Pembayaran Hutang | Pemilik Toko | FR-05, FR-06 | 1. Pilih pelanggan<br>2. Pilih hutang<br>3. Isi nominal bayar<br>4. Simpan<br>5. Sistem hitung sisa hutang (UC-15) dan perbarui status (UC-13) | Pelanggan tanpa hutang aktif → "Tidak ada hutang"<br>Nominal ≤ 0 / huruf → "Nominal harus angka lebih dari 0"<br>Nominal > sisa hutang → "Nominal melebihi sisa hutang" | Pembayaran tercatat, sisa hutang terbarui, status Lunas jika sisa 0 |
| UC-07 | Atur Jatuh Tempo | Pemilik Toko | FR-07 | 1. Pilih hutang<br>2. Isi tanggal<br>3. Simpan | Tanggal kosong / sebelum hari ini → "Tanggal jatuh tempo tidak valid"<br>Hutang sudah Lunas → "Hutang sudah lunas" | Tanggal jatuh tempo tersimpan, status dihitung ulang |
| UC-08 | Lihat Informasi Hutang | Pelanggan | FR-08, FR-11 | 1. Login sebagai Pelanggan<br>2. Buka Informasi Hutang<br>3. Sistem menampilkan status hutang (UC-13) | Tidak ada hutang → "Tidak ada hutang" | Nominal, sisa hutang, jatuh tempo, status (Belum Lunas / Lunas / Terlambat), status pengajuan perpanjangan |
| UC-09 | Ajukan Perpanjangan | Pelanggan | FR-09 | 1. Buka Informasi Hutang<br>2. Pilih hutang, pilih Ajukan Perpanjangan<br>3. Isi tanggal baru & alasan<br>4. Kirim | Alasan kosong → "Alasan wajib diisi"<br>Tanggal baru ≤ jatuh tempo lama atau sebelum hari ini → "Tanggal baru tidak valid"<br>Pengajuan sebelumnya masih menunggu → "Pengajuan sebelumnya masih menunggu"<br>Hutang sudah Lunas → "Hutang sudah lunas" | Pengajuan berstatus Menunggu Persetujuan |
| UC-10 | Setuju/Tolak Perpanjangan | Pemilik Toko | FR-10 | 1. Buka daftar pengajuan<br>2. Pilih pengajuan<br>3. Pilih Setuju atau Tolak | Tidak ada pengajuan → "Pengajuan tidak ditemukan"<br>Pengajuan sudah diproses → "Pengajuan sudah diproses"<br>Setuju, tanggal pengajuan ≤ jatuh tempo saat ini → "Tanggal pengajuan tidak berlaku" | Setuju: jatuh tempo diubah, status Disetujui, status hutang dihitung ulang<br>Tolak: jatuh tempo tetap, status Ditolak |
| UC-11 | Lihat Laporan Piutang | Pemilik Toko | FR-14, FR-11 | 1. Buka Laporan Piutang<br>2. Filter pelanggan / status<br>3. Sistem menampilkan status hutang (UC-13) | Filter tanpa hasil → "Data tidak ditemukan" | Laporan piutang sesuai filter |
| UC-12 | Lihat Riwayat Transaksi | Pemilik Toko, Pelanggan | FR-13, NFR-02 | 1. Buka Riwayat Transaksi<br>2. (Opsional) filter tanggal; Pemilik Toko juga bisa filter pelanggan | Belum ada transaksi → "Belum ada riwayat"<br>Tanggal akhir < tanggal awal → "Rentang tanggal tidak valid"<br>Pelanggan hanya melihat milik sendiri | Daftar kasbon & pembayaran |
| UC-13 | Tampilkan Status Hutang *(include)* | Sistem | FR-11 | 1. Sistem baca sisa hutang & jatuh tempo<br>2. Sistem hitung status saat ditampilkan | - | Sisa = 0 → **Lunas**<br>Sisa > 0 dan jatuh tempo ≥ hari ini → **Belum Lunas**<br>Sisa > 0 dan jatuh tempo < hari ini → **Terlambat** |
| UC-14 | Cek Pembatasan Kasbon *(include)* | Sistem | FR-12 | 1. Sistem cari hutang pelanggan berstatus Terlambat | Ada hutang Terlambat → kasbon baru ditolak | Pelanggan boleh / tidak boleh kasbon baru |
| UC-15 | Hitung Sisa Hutang *(include)* | Sistem | FR-06 | 1. Sistem hitung sisa = total hutang − total pembayaran | Hasil < 0 → pembayaran ditolak | Sisa hutang terbarui (tidak pernah negatif) |

## 5. Traceability Requirement → Use Case

| Requirement | Use Case |
|---|---|
| FR-01 | UC-01, UC-02 |
| FR-02 | UC-03 |
| FR-03 | UC-04 |
| FR-04 | UC-05 |
| FR-05 | UC-06 |
| FR-06 | UC-05, UC-06, UC-15 |
| FR-07 | UC-07 |
| FR-08 | UC-08 |
| FR-09 | UC-09 |
| FR-10 | UC-10 |
| FR-11 | UC-04, UC-08, UC-11, UC-13 |
| FR-12 | UC-05, UC-14 |
| FR-13 | UC-12 |
| FR-14 | UC-11 |
| NFR-02 | UC-01, UC-03, UC-12 |