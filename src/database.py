import hashlib
from datetime import datetime, date
from decimal import Decimal
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "bongus_db",
}


def get_connection(use_db: bool = True):
    cfg = DB_CONFIG.copy()
    if not use_db:
        cfg.pop("database", None)
    return mysql.connector.connect(**cfg)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_database() -> None:
    """Membuat database, 5 tabel sesuai ERD, dan akun default Admin jika belum ada."""
    try:
        conn = get_connection(use_db=False)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        cursor.execute(f"USE {DB_CONFIG['database']}")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id_user INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(64) NOT NULL,
                role ENUM('Admin', 'Pelanggan') NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pelanggan (
                id_pelanggan INT AUTO_INCREMENT PRIMARY KEY,
                id_user INT NOT NULL UNIQUE,
                nama_pelanggan VARCHAR(100) NOT NULL,
                nomor_hp VARCHAR(20) NOT NULL,
                alamat TEXT NOT NULL,
                FOREIGN KEY (id_user) REFERENCES users(id_user)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS kasbon (
                id_kasbon INT AUTO_INCREMENT PRIMARY KEY,
                id_pelanggan INT NOT NULL,
                tanggal_kasbon DATE NOT NULL,
                jumlah_kasbon DECIMAL(12,2) NOT NULL,
                tanggal_jatuh_tempo DATE NOT NULL,
                FOREIGN KEY (id_pelanggan) REFERENCES pelanggan(id_pelanggan)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pembayaran (
                id_pembayaran INT AUTO_INCREMENT PRIMARY KEY,
                id_kasbon INT NOT NULL,
                tanggal_pembayaran DATE NOT NULL,
                jumlah_pembayaran DECIMAL(12,2) NOT NULL,
                FOREIGN KEY (id_kasbon) REFERENCES kasbon(id_kasbon)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pengajuan_perpanjangan (
                id_pengajuan INT AUTO_INCREMENT PRIMARY KEY,
                id_kasbon INT NOT NULL,
                tanggal_pengajuan DATE NOT NULL,
                tanggal_perpanjangan DATE NOT NULL,
                alasan TEXT NOT NULL,
                status_pengajuan ENUM('Menunggu', 'Disetujui', 'Ditolak') NOT NULL DEFAULT 'Menunggu',
                FOREIGN KEY (id_kasbon) REFERENCES kasbon(id_kasbon)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT
            )
        """)

        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                ("admin", hash_password("admin123"), "Admin"),
            )

        conn.commit()
        cursor.close()
        conn.close()
    except Error as err:
        print(f"[ERROR] Gagal menginisialisasi database: {err}")


def format_rupiah(amount: int | float | Decimal) -> str:
    return f"Rp{int(amount):,}".replace(",", ".")


def format_date_display(date_val) -> str:
    if isinstance(date_val, (datetime, date)):
        return date_val.strftime("%d-%m-%Y")
    try:
        dt = datetime.strptime(str(date_val), "%Y-%m-%d")
        return dt.strftime("%d-%m-%Y")
    except ValueError:
        return str(date_val)


def validate_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def pause():
    input("\nTekan Enter untuk melanjutkan...")
