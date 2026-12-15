from datetime import date, datetime
from mysql.connector import Error
from database import get_connection, format_rupiah, format_date_display, validate_date, pause
from debts import check_debt_status


def request_extension(id_pelanggan: int):
    print("\n--- REQUEST DUE DATE EXTENSION ---")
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
            HAVING sisa_hutang > 0
            ORDER BY k.id_kasbon ASC
            """,
            (id_pelanggan,),
        )
        unpaid_debts = cursor.fetchall()

        if not unpaid_debts:
            print("Anda tidak memiliki hutang aktif yang dapat diajukan perpanjangan.")
            cursor.close()
            conn.close()
            return

        print(f"{'Debt ID':<8} | {'Remaining Debt':<15} | {'Current Due Date':<16} | {'Status'}")
        print("-" * 60)
        for d in unpaid_debts:
            st = check_debt_status(d["sisa_hutang"], d["tanggal_jatuh_tempo"])
            print(
                f"{d['id_kasbon']:<8} | {format_rupiah(d['sisa_hutang']):<15} | "
                f"{format_date_display(d['tanggal_jatuh_tempo']):<16} | {st}"
            )

        try:
            id_kasbon = int(input("\nEnter Debt ID              : ").strip())
        except ValueError:
            print("[ERROR] Menu selection is not valid.")
            cursor.close()
            conn.close()
            return

        selected = next((d for d in unpaid_debts if d["id_kasbon"] == id_kasbon), None)
        if not selected:
            print("[ERROR] Debt record not found.")
            cursor.close()
            conn.close()
            return

        cursor.execute(
            "SELECT COUNT(*) AS jumlah FROM pengajuan_perpanjangan "
            "WHERE id_kasbon = %s AND status_pengajuan = 'Menunggu'",
            (id_kasbon,),
        )
        
        if cursor.fetchone()["jumlah"] > 0:
            print("[ERROR] A previous extension request is still pending.")
            cursor.close()
            conn.close()
            return

        new_due_str = input("Requested Due Date (YYYY-MM-DD): ").strip()
        if not validate_date(new_due_str):
            print("[ERROR] Invalid date format. Use YYYY-MM-DD.")
            cursor.close()
            conn.close()
            return

        new_due_dt = datetime.strptime(new_due_str, "%Y-%m-%d").date()
        curr_due = selected["tanggal_jatuh_tempo"]
        if isinstance(curr_due, str):
            curr_due = datetime.strptime(curr_due, "%Y-%m-%d").date()

        if new_due_dt <= curr_due:
            print("[ERROR] Requested due date must be after current due date.")
            cursor.close()
            conn.close()
            return

        alasan = input("Reason for Extension       : ").strip()
        if not alasan:
            print("[ERROR] Reason is required.")
            cursor.close()
            conn.close()
            return

        today_str = date.today().strftime("%Y-%m-%d")
        cursor.execute(
            """
            INSERT INTO pengajuan_perpanjangan
                (id_kasbon, tanggal_pengajuan, tanggal_perpanjangan, alasan, status_pengajuan)
            VALUES (%s, %s, %s, %s, 'Menunggu')
            """,
            (id_kasbon, today_str, new_due_str, alasan),
        )
        conn.commit()
        cursor.close()
        conn.close()
        print("[SUCCESS] Extension request submitted.")
    except Error as err:
        print(f"[ERROR] Database error: {err}")


def view_extension_status(id_pelanggan: int):
    print("\n--- MY EXTENSION REQUESTS ---")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT pp.id_pengajuan, pp.id_kasbon, pp.tanggal_pengajuan,
                   pp.tanggal_perpanjangan, pp.alasan, pp.status_pengajuan
            FROM pengajuan_perpanjangan pp
            JOIN kasbon k ON pp.id_kasbon = k.id_kasbon
            WHERE k.id_pelanggan = %s
            ORDER BY pp.id_pengajuan ASC
            """,
            (id_pelanggan,),
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            print("Belum ada riwayat pengajuan perpanjangan.")
            return

        print(f"{'ID':<4} | {'Debt ID':<8} | {'Requested Due':<14} | {'Status':<11} | {'Reason'}")
        print("-" * 72)
        for r in rows:
            print(
                f"{r['id_pengajuan']:<4} | {r['id_kasbon']:<8} | "
                f"{format_date_display(r['tanggal_perpanjangan']):<14} | "
                f"{r['status_pengajuan']:<11} | {r['alasan']}"
            )
    except Error:
        print("[ERROR] Data file could not be accessed.")


def view_all_extensions():
    print("\n--- EXTENSION REQUESTS ---")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT pp.id_pengajuan, pp.id_kasbon, p.nama_pelanggan,
                   k.tanggal_jatuh_tempo AS due_lama,
                   pp.tanggal_perpanjangan AS due_baru,
                   pp.alasan, pp.status_pengajuan
            FROM pengajuan_perpanjangan pp
            JOIN kasbon k ON pp.id_kasbon = k.id_kasbon
            JOIN pelanggan p ON k.id_pelanggan = p.id_pelanggan
            ORDER BY pp.id_pengajuan ASC
            """
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            print("Belum ada pengajuan perpanjangan.")
            return

        print(
            f"{'ID':<4} | {'Customer':<15} | {'Debt':<5} | {'Old Due':<12} | "
            f"{'New Due':<12} | {'Status':<10} | {'Reason'}"
        )
        print("-" * 86)
        for r in rows:
            print(
                f"{r['id_pengajuan']:<4} | {r['nama_pelanggan']:<15} | {r['id_kasbon']:<5} | "
                f"{format_date_display(r['due_lama']):<12} | {format_date_display(r['due_baru']):<12} | "
                f"{r['status_pengajuan']:<10} | {r['alasan']}"
            )
    except Error:
        print("[ERROR] Data file could not be accessed.")


def process_extension(approve: bool):
    view_all_extensions()
    try:
        id_pengajuan = int(input("\nEnter Extension ID: ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM pengajuan_perpanjangan WHERE id_pengajuan = %s",
            (id_pengajuan,),
        )
        req = cursor.fetchone()
        if not req:
            print("[ERROR] Extension request not found.")
            cursor.close()
            conn.close()
            return

        if req["status_pengajuan"] != "Menunggu":
            print(f"[ERROR] Request already processed ({req['status_pengajuan']}).")
            cursor.close()
            conn.close()
            return

        if approve:
            cursor.execute(
                "UPDATE pengajuan_perpanjangan SET status_pengajuan = 'Disetujui' WHERE id_pengajuan = %s",
                (id_pengajuan,),
            )
            cursor.execute(
                "UPDATE kasbon SET tanggal_jatuh_tempo = %s WHERE id_kasbon = %s",
                (req["tanggal_perpanjangan"], req["id_kasbon"]),
            )
            conn.commit()
            print("[SUCCESS] Extension request approved.")
        else:
            cursor.execute(
                "UPDATE pengajuan_perpanjangan SET status_pengajuan = 'Ditolak' WHERE id_pengajuan = %s",
                (id_pengajuan,),
            )
            conn.commit()
            print("[SUCCESS] Extension request rejected.")

        cursor.close()
    except Error as err:
        if conn:
            conn.rollback()
        print(f"[ERROR] Database error: {err}")
    finally:
        if conn and conn.is_connected():
            conn.close()


def manage_extension():
    while True:
        print("\n========================================")
        print("           MANAGE EXTENSIONS")
        print("========================================")
        print("1. View Extension Requests")
        print("2. Approve Extension")
        print("3. Reject Extension")
        print("0. Back")
        print("----------------------------------------")
        choice = input("Select Menu: ").strip()

        if choice == "1":
            view_all_extensions()
            pause()
        elif choice == "2":
            process_extension(approve=True)
            pause()
        elif choice == "3":
            process_extension(approve=False)
            pause()
        elif choice == "0":
            break
        else:
            print("[ERROR] Menu selection is not valid.")
