# BONGUS Testing Cases

## Test Cases (Run 1)

| ID | Input | Expected | Actual | Result |
|----|-------|----------|--------|--------|
| T01 | Login `admin`/`admin123` | Masuk Admin Dashboard | Sesuai | Pass |
| T02 | Login `admin`/`salah` | `Username or password is incorrect.` | Sesuai | Pass |
| T03 ⚠ | Login username kosong | Pesan data wajib diisi | `Username or password is incorrect.` | Fail |
| T04 | Tambah pelanggan `Andi`, `082123456789`, `andi`/`andi123` | Tersimpan dan bisa login | Sesuai | Pass |
| T05 | Kasbon Andi `400000`, H+14 | ID 1, sisa Rp400.000, Belum Lunas | Sesuai | Pass |
| T06 | Kasbon Budi `300000`, H-5 | ID 2, sisa Rp300.000, Terlambat | Sesuai | Pass |
| T07 | Hapus Andi (masih berhutang) | `Customer still has unpaid debt and cannot be deleted.` | Sesuai | Pass |
| T08 | Buka Admin Dashboard | 4 pelanggan, piutang Rp700.000, 2 belum lunas, 1 terlambat | Sesuai | Pass |
| T09 | Kasbon Andi `200000`, H+14 | ID 3, sisa Rp200.000, Belum Lunas | Sesuai | Pass |
| T10 | Kasbon Andi `abc`, `0`, `-5000` | Semua ditolak | Sesuai | Pass |
| T11 | Kasbon Budi `100000` (ada hutang terlambat) | `Customer has overdue debt.` | Sesuai | Pass |
| T12 | Bayar ID 1 `100000` | Sisa Rp300.000, Belum Lunas | Sesuai | Pass |
| T13 | Kasbon Citra `400000`, H+14, lalu bayar ID 4 `400000` | ID 4 Lunas | Sesuai | Pass |
| T14 | Kasbon Citra `400000`, H+14 | ID 5, sisa Rp400.000, Belum Lunas | Sesuai | Pass |
| T15 | Bayar ID 5 `400001` | `Payment amount exceeds remaining debt.` | Sesuai | Pass |
| T16 | Bayar ID 4 (sudah lunas) `1000` | `This debt is already paid off.` | Sesuai | Pass |
| T17 ⚠ | Ubah jatuh tempo ID 5 ke H-1 | Ditolak | Diterima, jadi Terlambat | Fail |
| T18 ⚠ | Ubah jatuh tempo ID 4 (lunas) ke H+30 | Ditolak | Diterima | Fail |
| T19 | Login Andi dan Budi, cek hutang | Andi: sisa Rp500.000, Belum Lunas. Budi: sisa Rp300.000, Terlambat | Sesuai | Pass |
| T20 | Andi ajukan perpanjangan ID 1 ke H+16, alasan `Belum menerima gaji` | Status Menunggu | Sesuai | Pass |
| T21 | Andi ajukan ID 3: alasan kosong (H+20), tanggal H+14, H+10 | Semua ditolak | Sesuai | Pass |
| T22 ⚠ | Andi ajukan lagi ID 1 ke H+18 (masih Menunggu) | Ditolak | Diterima, ada 2 pengajuan Menunggu | Fail |
| T23 | Budi ajukan ID 2 ke H+10, alasan `Menunggu gaji` | Status Menunggu | Sesuai | Pass |
| T24 | Admin setujui pengajuan Budi | Disetujui, jatuh tempo H+10, Belum Lunas | Sesuai | Pass |
| T25 | Admin tolak pengajuan Andi (T20) | Ditolak, jatuh tempo tetap H+14 | Sesuai | Pass |
| T26 | Admin setujui lagi pengajuan Budi | `Request already processed (Disetujui).` | Sesuai | Pass |
| T27 | Andi buka riwayat transaksi | 3 transaksi, hanya milik Andi | Sesuai | Pass |
| T28 | Admin buka riwayat transaksi | 5 kasbon, 2 pembayaran | Sesuai | Pass |
| T29 ⚠ | Laporan piutang, filter Terlambat | Hanya ID 5 tampil | Filter tidak tersedia | Fail |
| T30 | Hapus Andi (tanpa kasbon) | Terhapus, tidak bisa login | Sesuai | Pass |

## Run 2 (setelah memperbaiki test yang Fail)

| ID | Actual | Result |
|----|--------|--------|
| ... | - | - |