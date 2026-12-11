# 1. Overview Sistem

BONGUS adalah aplikasi pengelolaan kasbon untuk Toko Bagus Jaya. Pemilik toko dapat mencatat kasbon, pembayaran, dan jatuh tempo pelanggan. Pelanggan dapat memantau hutang, sisa hutang, dan riwayat transaksi, serta mengajukan perpanjangan jatuh tempo.

# 2. Use Case Table

| ID | Nama | Actor | Requirement | Step | Wrong Input / Alternatif | Hasil |
|---|---|---|---|---|---|---|
| UC-01 | Login | Pemilik, Pelanggan | FR-01, NFR-02 | 1. Buka halaman login<br>2. Isi username & password<br>3. Klik Login | Kolom kosong → "Data wajib diisi"<br>Password salah → "Username/password salah" | Masuk ke halaman sesuai peran |
| UC-02 | Logout | Pemilik, Pelanggan | FR-01 | 1. Klik Logout<br>2. Konfirmasi | Batal → tetap di halaman | Sesi berakhir, kembali ke login |
| UC-03 | Kelola Data Pelanggan | Pemilik | FR-02 | 1. Buka menu Pelanggan<br>2. Pilih tambah/ubah/hapus<br>3. Isi form<br>4. Simpan | Nama/No. HP kosong → ditolak<br>Data duplikat → ditolak<br>Hapus pelanggan masih berhutang → ditolak | Data pelanggan tersimpan |
| UC-04 | Lihat Dashboard | Pemilik | FR-03 | 1. Login<br>2. Buka Dashboard | Data kosong → tampil 0 | Total piutang, jumlah pelanggan, hutang belum lunas |
| UC-05 | Catat Kasbon | Pemilik | FR-04, FR-12 | 1. Pilih pelanggan<br>2. Sistem cek pembatasan kasbon<br>3. Isi nominal & keterangan<br>4. Simpan | Pelanggan punya hutang lewat jatuh tempo → kasbon ditolak<br>Nominal ≤ 0 / huruf → ditolak<br>Pelanggan belum dipilih → ditolak | Kasbon tercatat, hutang bertambah |
| UC-06 | Catat Pembayaran Hutang | Pemilik | FR-05, FR-06 | 1. Pilih pelanggan<br>2. Isi nominal bayar<br>3. Simpan<br>4. Sistem hitung sisa hutang | Nominal > sisa hutang → ditolak<br>Nominal ≤ 0 / huruf → ditolak | Sisa hutang terbarui, status Lunas jika 0 |
| UC-07 | Atur Jatuh Tempo | Pemilik | FR-07 | 1. Pilih hutang<br>2. Pilih tanggal<br>3. Simpan | Tanggal sebelum hari ini → ditolak<br>Tanggal kosong → ditolak | Tanggal jatuh tempo tersimpan |
| UC-08 | Lihat Informasi Hutang | Pelanggan | FR-08, FR-11 | 1. Login<br>2. Buka Informasi Hutang | Tidak ada hutang → tampil "Tidak ada hutang" | Nominal, sisa hutang, jatuh tempo, status (Belum Lunas/Lunas/Terlambat) |
| UC-09 | Ajukan Perpanjangan | Pelanggan | FR-09 | 1. Buka Informasi Hutang<br>2. Klik Ajukan Perpanjangan<br>3. Pilih tanggal baru & isi alasan<br>4. Kirim | Alasan kosong → ditolak<br>Tanggal baru ≤ jatuh tempo lama → ditolak<br>Pengajuan sebelumnya masih menunggu → ditolak | Pengajuan berstatus Menunggu |
| UC-10 | Setuju/Tolak Perpanjangan | Pemilik | FR-10 | 1. Buka daftar pengajuan<br>2. Pilih pengajuan<br>3. Klik Setuju/Tolak | Pengajuan sudah diproses → tombol nonaktif | Setuju: jatuh tempo diubah<br>Tolak: tetap |
| UC-11 | Lihat Laporan Piutang | Pemilik | FR-14, FR-11 | 1. Buka Laporan Piutang<br>2. Filter pelanggan/status<br>3. Tampilkan | Filter tanpa hasil → "Data tidak ditemukan" | Laporan piutang sesuai filter |
| UC-12 | Lihat Riwayat Transaksi | Pemilik, Pelanggan | FR-13 | 1. Buka Riwayat Transaksi<br>2. (Opsional) filter tanggal | Belum ada transaksi → "Belum ada riwayat"<br>Pelanggan hanya bisa lihat milik sendiri | Daftar kasbon & pembayaran |