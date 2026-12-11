from mysql.connector import Error, IntegrityError
from database import get_connection, hash_password, pause


def add_customer():
    print("\n--- ADD CUSTOMER ---")
    nama = input("Customer Name  : ").strip()
    nomor_hp = input("Phone Number   : ").strip()
    alamat = input("Address        : ").strip()
    username = input("Login Username : ").strip().lower()
    password = input("Login Password : ").strip()

    if not nama or not nomor_hp or not alamat or not username or not password:
        print("[ERROR] All fields are required.")
        return

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # 1. Buat akun di tabel users
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
            (username, hash_password(password), "Pelanggan"),
        )
        id_user = cursor.lastrowid

        # 2. Simpan profil pelanggan yang terhubung dengan id_user (relasi 1:1)
        cursor.execute(
            """
            INSERT INTO pelanggan (id_user, nama_pelanggan, nomor_hp, alamat)
            VALUES (%s, %s, %s, %s)
            """,
            (id_user, nama, nomor_hp, alamat),
        )

        conn.commit()
        cursor.close()
        print("[SUCCESS] Customer added successfully.")
    except IntegrityError:
        if conn:
            conn.rollback()
        print("[ERROR] Username already exists.")
    except Error as err:
        if conn:
            conn.rollback()
        print(f"[ERROR] Database error: {err}")
    finally:
        if conn and conn.is_connected():
            conn.close()


def view_customers():
    print("\n--- CUSTOMER LIST ---")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT p.id_pelanggan, p.nama_pelanggan, p.nomor_hp, p.alamat, u.username
            FROM pelanggan p
            JOIN users u ON p.id_user = u.id_user
            ORDER BY p.id_pelanggan ASC
            """
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            print("Belum ada data pelanggan.")
            return

        print(f"{'ID':<5} | {'Name':<18} | {'Phone':<14} | {'Username':<14} | {'Address'}")
        print("-" * 78)
        for r in rows:
            print(
                f"{r['id_pelanggan']:<5} | {r['nama_pelanggan']:<18} | "
                f"{r['nomor_hp']:<14} | {r['username']:<14} | {r['alamat']}"
            )
    except Error:
        print("[ERROR] Data file could not be accessed.")


def update_customer():
    view_customers()
    try:
        cid = int(input("\nEnter Customer ID to update: ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pelanggan WHERE id_pelanggan = %s", (cid,))
        customer = cursor.fetchone()

        if not customer:
            print("[ERROR] Customer not found.")
            cursor.close()
            conn.close()
            return

        new_nama = input(f"New Name ({customer['nama_pelanggan']}): ").strip() or customer["nama_pelanggan"]
        new_hp = input(f"New Phone ({customer['nomor_hp']}): ").strip() or customer["nomor_hp"]
        new_alamat = input(f"New Address ({customer['alamat']}): ").strip() or customer["alamat"]

        cursor.execute(
            """
            UPDATE pelanggan
            SET nama_pelanggan = %s, nomor_hp = %s, alamat = %s
            WHERE id_pelanggan = %s
            """,
            (new_nama, new_hp, new_alamat, cid),
        )
        conn.commit()
        cursor.close()
        conn.close()
        print("[SUCCESS] Customer updated successfully.")
    except Error as err:
        print(f"[ERROR] Database error: {err}")


def delete_customer():
    view_customers()
    try:
        cid = int(input("\nEnter Customer ID to delete: ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT id_user FROM pelanggan WHERE id_pelanggan = %s", (cid,))
        customer = cursor.fetchone()
        if not customer:
            print("[ERROR] Customer not found.")
            cursor.close()
            conn.close()
            return

        # Cek apakah pelanggan masih memiliki sisa hutang belum lunas
        cursor.execute(
            """
            SELECT k.id_kasbon,
                   (k.jumlah_kasbon - COALESCE(SUM(pb.jumlah_pembayaran), 0)) AS sisa_hutang
            FROM kasbon k
            LEFT JOIN pembayaran pb ON k.id_kasbon = pb.id_kasbon
            WHERE k.id_pelanggan = %s
            GROUP BY k.id_kasbon, k.jumlah_kasbon
            HAVING sisa_hutang > 0
            """,
            (cid,),
        )
        if cursor.fetchone():
            print("[ERROR] Customer still has unpaid debt and cannot be deleted.")
            cursor.close()
            conn.close()
            return

        # Hapus anak terlebih dahulu (pelanggan), lalu induk (users) sesuai ON DELETE RESTRICT
        cursor.execute("DELETE FROM pelanggan WHERE id_pelanggan = %s", (cid,))
        cursor.execute("DELETE FROM users WHERE id_user = %s", (customer["id_user"],))

        conn.commit()
        cursor.close()
        print("[SUCCESS] Customer deleted successfully.")
    except IntegrityError:
        if conn:
            conn.rollback()
        print("[ERROR] Customer has transaction history and cannot be deleted.")
    except Error as err:
        if conn:
            conn.rollback()
        print(f"[ERROR] Database error: {err}")
    finally:
        if conn and conn.is_connected():
            conn.close()


def manage_customers():
    while True:
        print("\n========================================")
        print("           MANAGE CUSTOMERS")
        print("========================================")
        print("1. Add Customer")
        print("2. View Customers")
        print("3. Update Customer")
        print("4. Delete Customer")
        print("0. Back")
        print("----------------------------------------")
        choice = input("Select Menu: ").strip()

        if choice == "1":
            add_customer()
            pause()
        elif choice == "2":
            view_customers()
            pause()
        elif choice == "3":
            update_customer()
            pause()
        elif choice == "4":
            delete_customer()
            pause()
        elif choice == "0":
            break
        else:
            print("[ERROR] Menu selection is not valid.")
