# BONGUS Testing Cases

## Test Cases (Run 1)

| ID | Input | Expected | Actual | Result |
|----|-------|----------|--------|--------|
| T01 | Login `admin`/`admin123` | Masuk Admin Dashboard | `[SUCCESS] Login successful.` | Pass |
| T02 | Login `admin`/`salah` | `Username or password is incorrect.` | `[ERROR] Username or password is incorrect.` | Pass |
| T03 ⚠ | Login username kosong | Pesan data wajib diisi | `[ERROR] Username or password is incorrect.` | Fail |
| T04 | Tambah pelanggan `Andi`, `082123456789`, `andi`/`andi123` | Tersimpan dan bisa login | `[SUCCESS] Customer added successfully.` | Pass |
| T05 | Kasbon Andi `400000`, H+14 | ID 1 sisa Rp400.000 Belum Lunas | `[SUCCESS] Debt recorded successfully.`<br>`Rp400.000`<br>`Belum Lunas` | Pass |
| T06 | Kasbon Budi `300000`, H-5 | ID 2 sisa Rp300.000 Terlambat | `[SUCCESS] Debt recorded successfully.`<br>`Rp300.000`<br>`Terlambat` | Pass |
| T07 | Hapus Andi (masih berhutang) | `Customer still has unpaid debt and cannot be deleted.` | `[ERROR] Customer still has unpaid debt and cannot be deleted.` | Pass |
| T08 | Buka Admin Dashboard | 4 pelanggan dan piutang Rp700.000 dan 2 belum lunas dan 1 terlambat | `Total Customers       : 4`<br>`Total Receivables     : Rp700.000`<br>`Unpaid Debts          : 2`<br>`Overdue Customers     : 1` | Pass |
| T09 | Kasbon Andi `200000`, H+14 | ID 3 sisa Rp200.000 Belum Lunas | `[SUCCESS] Debt recorded successfully.`<br>`Rp200.000`<br>`Belum Lunas` | Pass |
| T10 | Kasbon Andi `abc`, `0`, `-5000` | Semua ditolak | `[ERROR] Invalid debt amount.`<br>`[ERROR] Debt amount must be greater than zero.`<br>`[ERROR] Debt amount must be greater than zero.` | Pass |
| T11 | Kasbon Budi `100000` (ada hutang terlambat) | `Customer has overdue debt.` | `[ERROR] Customer has overdue debt.` | Pass |
| T12 | Bayar ID 1 `100000` | Sisa Rp300.000 Belum Lunas | `[SUCCESS] Payment recorded successfully.`<br>`Rp300.000`<br>`Belum Lunas` | Pass |
| T13 | Kasbon Citra `400000`, H+14, lalu bayar ID 4 `400000` | ID 4 Lunas | `[SUCCESS] Debt recorded successfully.`<br>`[SUCCESS] Payment recorded successfully.`<br>`Rp0`<br>`Lunas` | Pass |
| T14 | Kasbon Citra `400000`, H+14 | ID 5 sisa Rp400.000 Belum Lunas | `[SUCCESS] Debt recorded successfully.`<br>`Rp400.000`<br>`Belum Lunas` | Pass |
| T15 | Bayar ID 5 `400001` | `Payment amount exceeds remaining debt.` | `[ERROR] Payment amount exceeds remaining debt.` | Pass |
| T16 | Bayar ID 4 (sudah lunas) `1000` | `This debt is already paid off.` | `[ERROR] This debt is already paid off.` | Pass |
| T17 ⚠ | Ubah jatuh tempo ID 5 ke H-1 | Ditolak | `[SUCCESS] Due date updated successfully.`<br>`Terlambat` | Fail |
| T18 ⚠ | Ubah jatuh tempo ID 4 (lunas) ke H+30 | Ditolak | `[SUCCESS] Due date updated successfully.` | Fail |
| T19 | Login Andi dan Budi, cek hutang | Andi sisa Rp500.000 Belum Lunas dan Budi sisa Rp300.000 Terlambat | `Remaining Debt   : Rp500.000`<br>`Debt Status      : Belum Lunas`<br>`Remaining Debt   : Rp300.000`<br>`Debt Status      : Terlambat` | Pass |
| T20 | Andi ajukan perpanjangan ID 1 ke H+16, alasan `Belum menerima gaji` | Status Menunggu | `[SUCCESS] Extension request submitted.`<br>`Menunggu` | Pass |
| T21 | Andi ajukan ID 3: alasan kosong (H+20), tanggal H+14, H+10 | Semua ditolak | `[ERROR] Reason is required.`<br>`[ERROR] Requested due date must be after current due date.`<br>`[ERROR] Requested due date must be after current due date.` | Pass |
| T22 ⚠ | Andi ajukan lagi ID 1 ke H+18 (masih Menunggu) | Ditolak | `[SUCCESS] Extension request submitted.` | Fail |
| T23 | Budi ajukan ID 2 ke H+10, alasan `Menunggu gaji` | Status Menunggu | `[SUCCESS] Extension request submitted.`<br>`Menunggu` | Pass |
| T24 | Admin setujui pengajuan Budi | Disetujui dengan jatuh tempo H+10 dan Belum Lunas | `[SUCCESS] Extension request approved.`<br>`Belum Lunas` | Pass |
| T25 | Admin tolak pengajuan Andi (T20) | Ditolak dengan jatuh tempo tetap H+14 | `[SUCCESS] Extension request rejected.` | Pass |
| T26 | Admin setujui lagi pengajuan Budi | `Request already processed (Disetujui).` | `[ERROR] Request already processed (Disetujui).` | Pass |
| T27 | Andi buka riwayat transaksi | 3 transaksi dan hanya milik Andi | `KASBON`<br>`KASBON`<br>`PEMBAYARAN` | Pass |
| T28 | Admin buka riwayat transaksi | 5 kasbon dan 2 pembayaran | `KASBON`<br>`KASBON`<br>`KASBON`<br>`KASBON`<br>`KASBON`<br>`PEMBAYARAN`<br>`PEMBAYARAN` | Pass |
| T29 ⚠ | Laporan piutang filter Terlambat | Hanya ID 5 tampil | `ID \| Customer \| Total Debt \| Total Paid \| Remaining Debt`<br>`Total Piutang Keseluruhan` | Fail |
| T30 | Hapus pelanggan ke-4 (tanpa kasbon) | Terhapus dan tidak bisa login | `[SUCCESS] Customer deleted successfully.`<br>`[ERROR] Username or password is incorrect.` | Pass |

## Test Cases (Run 2)

Run 2 memakai database lanjutan dari Run 1 dan hanya mengulang test yang Fail di Run 1.

| ID | Input | Expected | Actual | Result |
|----|-------|----------|--------|--------|
| T03 | Login username kosong lalu ulangi dengan password kosong | `Field cannot be blank.` | `[ERROR] Field cannot be blank.` | Pass |
| T17 | Ubah jatuh tempo ID 5 ke H-1 | `Due date cannot be before today.` dan jatuh tempo tidak berubah | `[ERROR] Due date cannot be before today.` | Pass |
| T18 | Ubah jatuh tempo ID 4 (lunas) ke H+30 | `This debt is already paid off.` dan jatuh tempo tidak berubah | `[ERROR] This debt is already paid off.` | Pass |
| T22 | Andi ajukan lagi ID 1 ke H+18 (pengajuan Menunggu dari Run 1 masih ada) | `A previous extension request is still pending.` dan tidak ada pengajuan baru | `[ERROR] A previous extension request is still pending.` | Pass |
| T29 | Debt Reports pilih filter `3` Terlambat | Hanya ID 5 (Citra) tampil dengan status Terlambat dan ringkasan total | `--- DEBT REPORT: TERLAMBAT ---`<br>`Citra Lestari`<br>`Terlambat`<br>`TOTAL (1)` | Pass |