# BONGUS Testing Cases

## Test Cases (Run 1)

| ID | Req | Input | Expected | Actual | Result |
|----|-----|-------|----------|--------|--------|
| T01 | FR-01 (UC-01) | Login `admin` / `admin123` | Masuk ke dashboard Pemilik Toko | - | Belum diuji |
| T02 | FR-01 (UC-01) | Login `admin` / `salah` | "Username atau password salah" | - | Belum diuji |
| T03 | FR-01 (UC-01) | Login dengan username kosong | "Data wajib diisi" | - | Belum diuji |
| T04 | FR-02 (UC-03) | Tambah pelanggan `Eka`, HP `081377778888`, username `eka`, password `eka123` | Pelanggan tersimpan, `eka` bisa Login | - | Belum diuji |
| T05 | FR-02 (UC-03) | Hapus pelanggan Andi yang masih berhutang | "Pelanggan masih memiliki hutang" | - | Belum diuji |
| T06 | FR-03 (UC-04) | Buka Dashboard (4 pelanggan, sisa hutang Rp400.000 dan Rp300.000) | Total piutang Rp700.000, pelanggan 4 | - | Belum diuji |
| T07 | FR-04 (UC-05) | Kasbon Andi 200000, jatuh tempo H+14 | Kasbon tercatat, sisa Rp200.000 | - | Belum diuji |
| T08 | FR-04 (UC-05) | Kasbon Andi nominal `abc` | "Nominal harus angka lebih dari 0" | - | Belum diuji |
| T09 | FR-12 (UC-05) | Kasbon Budi yang punya hutang lewat jatuh tempo | "Pelanggan memiliki hutang terlambat" | - | Belum diuji |
| T10 | FR-05, FR-06 (UC-06) | Bayar 100000 pada hutang sisa 400000 | Sisa Rp300.000, status Belum Lunas | - | Belum diuji |
| T11 | FR-05, FR-06 (UC-06) | Bayar 400000 pada hutang sisa 400000 | Sisa Rp0, status Lunas | - | Belum diuji |
| T12 | FR-05 (UC-06) | Bayar 400001 pada hutang sisa 400000 | "Nominal melebihi sisa hutang" | - | Belum diuji |
| T13 | FR-07 (UC-07) | Ubah jatuh tempo ke H-1 | "Tanggal jatuh tempo tidak valid" | - | Belum diuji |
| T14 | FR-08, FR-11 (UC-08) | Login Andi, buka Informasi Hutang (total 500000, dibayar 100000, jatuh tempo H+9) | Sisa Rp400.000, status Belum Lunas | - | Belum diuji |
| T15 | FR-11 (UC-08) | Login Budi, buka Informasi Hutang (sisa 300000, jatuh tempo H-5) | Status Terlambat | - | Belum diuji |
| T16 | FR-09 (UC-09) | Andi ajukan tanggal baru H+16, alasan `Belum menerima gaji` | Pengajuan tersimpan, status Menunggu Persetujuan | - | Belum diuji |
| T17 | FR-09 (UC-09) | Ajukan perpanjangan dengan alasan kosong | "Alasan wajib diisi" | - | Belum diuji |
| T18 | FR-10 (UC-10) | Setujui pengajuan (jatuh tempo H-5, tanggal diminta H+10) | Jatuh tempo menjadi H+10, status Disetujui | - | Belum diuji |
| T19 | FR-13 (UC-12) | Login Andi, buka Riwayat Transaksi | Hanya kasbon dan pembayaran milik Andi | - | Belum diuji |
| T20 | FR-14 (UC-11) | Laporan Piutang, filter status Terlambat | Hanya hutang berstatus Terlambat tampil | - | Belum diuji |

## Run 2 (setelah memperbaiki test yang Fail)

| ID | Actual | Result |
|----|--------|--------|
| ... | - | - |