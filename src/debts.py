from datetime import date, datetime
from decimal import Decimal
from mysql.connector import Error
from database import (
    get_connection,
    format_rupiah,
    format_date_display,
    validate_date,
    pause,
)
from customers import view_customers


def check_debt_status(sisa_hutang: Decimal | float | int, tanggal_jatuh_tempo) -> str:
    if Decimal(str(sisa_hutang)) <= 0:
        return "Lunas"
    if isinstance(tanggal_jatuh_tempo, str):
        due_dt = datetime.strptime(tanggal_jatuh_tempo, "%Y-%m-%d").date()
    elif isinstance(tanggal_jatuh_tempo, datetime):
        due_dt = tanggal_jatuh_tempo.date()
    else:
        due_dt = tanggal_jatuh_tempo

    if date.today() > due_dt:
        return "Terlambat"
    return "Belum Lunas"


def check_debt_limit(id_pelanggan: int) -> bool:
    """Mengembalikan True jika pelanggan tidak memiliki hutang yang terlambat."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT k.id_kasbon, k.tanggal_jatuh_tempo,
               (k.jumlah_kasbon - COALESCE(SUM(pb.jumlah_pembayaran), 0)) AS sisa_hutang
        FROM kasbon k
        LEFT JOIN pembayaran pb ON k.id_kasbon = pb.id_kasbon
        WHERE k.id_pelanggan = %s
        GROUP BY k.id_kasbon, k.jumlah_kasbon, k.tanggal_jatuh_tempo
        """,
        (id_pelanggan,),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    for r in rows:
        if check_debt_status(r["sisa_hutang"], r["tanggal_jatuh_tempo"]) == "Terlambat":
            return False
    return True


def add_debt():
    print("\n--- ADD DEBT ---")
    view_customers()
    try:
        id_pelanggan = int(input("\nEnter Customer ID       : ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id_pelanggan, nama_pelanggan FROM pelanggan WHERE id_pelanggan = %s",
            (id_pelanggan,),
        )
        customer = cursor.fetchone()
        if not customer:
            print("[ERROR] Customer not found.")
            cursor.close()
            conn.close()
            return

        if not check_debt_limit(id_pelanggan):
            print("[ERROR] Customer has overdue debt.")
            cursor.close()
            conn.close()
            return

        try:
            jumlah = Decimal(input("Debt Amount (Rp)        : ").strip())
            if jumlah <= 0:
                print("[ERROR] Debt amount must be greater than zero.")
                cursor.close()
                conn.close()
                return
        except Exception:
            print("[ERROR] Invalid debt amount.")
            cursor.close()
            conn.close()
            return

        due_date_str = input("Due Date (YYYY-MM-DD)   : ").strip()
        if not validate_date(due_date_str):
            print("[ERROR] Invalid date format. Use YYYY-MM-DD.")
            cursor.close()
            conn.close()
            return

        today_str = date.today().strftime("%Y-%m-%d")
        cursor.execute(
            """
            INSERT INTO kasbon (id_pelanggan, tanggal_kasbon, jumlah_kasbon, tanggal_jatuh_tempo)
            VALUES (%s, %s, %s, %s)
            """,
            (id_pelanggan, today_str, jumlah, due_date_str),
        )
        conn.commit()
        cursor.close()
        conn.close()
        print("[SUCCESS] Debt recorded successfully.")
    except Error as err:
        print(f"[ERROR] Database error: {err}")


def view_debts(id_pelanggan: int | None = None):
    print("\n--- DEBT LIST ---")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT k.id_kasbon, p.nama_pelanggan, k.tanggal_kasbon,
                   k.jumlah_kasbon, COALESCE(SUM(pb.jumlah_pembayaran), 0) AS total_bayar,
                   (k.jumlah_kasbon - COALESCE(SUM(pb.jumlah_pembayaran), 0)) AS sisa_hutang,
                   k.tanggal_jatuh_tempo
            FROM kasbon k
            JOIN pelanggan p ON k.id_pelanggan = p.id_pelanggan
            LEFT JOIN pembayaran pb ON k.id_kasbon = pb.id_kasbon
        """
        params = ()
        if id_pelanggan is not None:
            query += " WHERE k.id_pelanggan = %s"
            params = (id_pelanggan,)

        query += """
            GROUP BY k.id_kasbon, p.nama_pelanggan, k.tanggal_kasbon,
                     k.jumlah_kasbon, k.tanggal_jatuh_tempo
            ORDER BY k.id_kasbon ASC
        """
        cursor.execute(query, params)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            print("Belum ada data kasbon.")
            return

        print(
            f"{'ID':<4} | {'Customer':<15} | {'Total':<13} | {'Paid':<13} | "
            f"{'Remaining':<13} | {'Due Date':<12} | {'Status'}"
        )
        print("-" * 92)
        for r in rows:
            status = check_debt_status(r["sisa_hutang"], r["tanggal_jatuh_tempo"])
            print(
                f"{r['id_kasbon']:<4} | {r['nama_pelanggan']:<15} | "
                f"{format_rupiah(r['jumlah_kasbon']):<13} | {format_rupiah(r['total_bayar']):<13} | "
                f"{format_rupiah(r['sisa_hutang']):<13} | {format_date_display(r['tanggal_jatuh_tempo']):<12} | {status}"
            )
    except Error:
        print("[ERROR] Data file could not be accessed.")


def set_due_date():
    print("\n--- MANAGE DUE DATES ---")
    view_debts()
    try:
        id_kasbon = int(input("\nEnter Debt ID to update due date: ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM kasbon WHERE id_kasbon = %s", (id_kasbon,))
        debt = cursor.fetchone()
        if not debt:
            print("[ERROR] Debt record not found.")
            cursor.close()
            conn.close()
            return

        cursor.execute(
            "SELECT COALESCE(SUM(jumlah_pembayaran), 0) AS total_bayar FROM pembayaran WHERE id_kasbon = %s",
            (id_kasbon,),
        )

        if cursor.fetchone()["total_bayar"] >= debt["jumlah_kasbon"]:
            print("[ERROR] This debt is already paid off.")
            cursor.close()
            conn.close()
            return

        new_due = input("New Due Date (YYYY-MM-DD): ").strip()
        if not validate_date(new_due):
            print("[ERROR] Invalid date format. Use YYYY-MM-DD.")
            cursor.close()
            conn.close()
            return

        if datetime.strptime(new_due, "%Y-%m-%d").date() < date.today():
            print("[ERROR] Due date cannot be before today.")
            cursor.close()
            conn.close()
            return

        cursor.execute(
            "UPDATE kasbon SET tanggal_jatuh_tempo = %s WHERE id_kasbon = %s",
            (new_due, id_kasbon),
        )
        conn.commit()
        cursor.close()
        conn.close()
        print("[SUCCESS] Due date updated successfully.")
    except Error as err:
        print(f"[ERROR] Database error: {err}")


def view_due_date(id_pelanggan: int):
    print("\n--- MY DUE DATES ---")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT k.id_kasbon, k.jumlah_kasbon,
                   (k.jumlah_kasbon - COALESCE(SUM(pb.jumlah_pembayaran), 0)) AS sisa_hutang,
                   k.tanggal_jatuh_tempo
            FROM kasbon k
            LEFT JOIN pembayaran pb ON k.id_kasbon = pb.id_kasbon
            WHERE k.id_pelanggan = %s
            GROUP BY k.id_kasbon, k.jumlah_kasbon, k.tanggal_jatuh_tempo
            ORDER BY k.tanggal_jatuh_tempo ASC
            """,
            (id_pelanggan,),
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            print("Anda tidak memiliki catatan kasbon.")
            return

        print(f"{'Debt ID':<8} | {'Remaining Debt':<15} | {'Due Date':<12} | {'Status'}")
        print("-" * 55)
        for r in rows:
            status = check_debt_status(r["sisa_hutang"], r["tanggal_jatuh_tempo"])
            print(
                f"{r['id_kasbon']:<8} | {format_rupiah(r['sisa_hutang']):<15} | "
                f"{format_date_display(r['tanggal_jatuh_tempo']):<12} | {status}"
            )
    except Error:
        print("[ERROR] Data file could not be accessed.")


def manage_debts():
    while True:
        print("\n========================================")
        print("             MANAGE DEBTS")
        print("========================================")
        print("1. Add Debt")
        print("2. View Debts")
        print("0. Back")
        print("----------------------------------------")
        choice = input("Select Menu: ").strip()

        if choice == "1":
            add_debt()
            pause()
        elif choice == "2":
            view_debts()
            pause()
        elif choice == "0":
            break
        else:
            print("[ERROR] Menu selection is not valid.")
