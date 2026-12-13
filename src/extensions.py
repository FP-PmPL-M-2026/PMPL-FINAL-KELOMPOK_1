from storage import (
    load_data,
    save_data,
    generate_id,
    format_date_display,
    validate_date,
    pause,
)
from debts import check_debt_status, sync_all_debt_statuses


def request_extension(customer_id: int):
    data = sync_all_debt_statuses(load_data())
    active_debts = [
        d for d in data["debts"] if d["customer_id"] == customer_id and d["remaining_debt"] > 0
    ]

    if not active_debts:
        print("[ERROR] Debt record not found.")
        return

    print("\n--- REQUEST DUE DATE EXTENSION ---")
    for d in active_debts:
        print(
            f"Debt ID: {d['debt_id']} | Current Due Date: {format_date_display(d['due_date'])} | Status: {d['status']}"
        )

    try:
        did = int(input("\nEnter Debt ID: ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    debt = next((d for d in active_debts if d["debt_id"] == did), None)
    if not debt:
        print("[ERROR] Debt record not found.")
        return

    new_due_date = input("Requested Due Date (YYYY-MM-DD): ").strip()
    if not validate_date(new_due_date):
        print("[ERROR] Invalid date format. Use YYYY-MM-DD.")
        return

    reason = input("Reason: ").strip()
    if not reason:
        print("[ERROR] Reason cannot be empty.")
        return

    ext_id = generate_id(data["extensions"], "extension_id")
    data["extensions"].append({
        "extension_id": ext_id,
        "debt_id": did,
        "customer_id": customer_id,
        "reason": reason,
        "requested_due_date": new_due_date,
        "status": "Menunggu Persetujuan",
    })

    if save_data(data):
        print("[SUCCESS] Extension request submitted.")


def view_customer_extensions(customer_id: int):
    data = load_data()
    exts = [e for e in data["extensions"] if e["customer_id"] == customer_id]
    print("\n--- MY EXTENSION REQUESTS ---")
    if not exts:
        print("Belum ada pengajuan perpanjangan.")
        return

    for e in exts:
        print(
            f"ID: {e['extension_id']} | Debt ID: {e['debt_id']} | "
            f"New Due Date: {format_date_display(e['requested_due_date'])} | "
            f"Reason: {e['reason']} | Status: {e['status']}"
        )


def view_all_extensions():
    data = load_data()
    print("\n--- EXTENSION REQUESTS ---")
    if not data["extensions"]:
        print("Belum ada pengajuan perpanjangan.")
        return

    for e in data["extensions"]:
        cust = next((c for c in data["customers"] if c["customer_id"] == e["customer_id"]), None)
        cname = cust["name"] if cust else "Unknown"
        print(
            f"Ext ID: {e['extension_id']} | Customer: {cname} | Debt ID: {e['debt_id']} | "
            f"Requested Date: {format_date_display(e['requested_due_date'])} | "
            f"Reason: {e['reason']} | Status: {e['status']}"
        )


def process_extension(approve: bool):
    data = load_data()
    view_all_extensions()
    if not data["extensions"]:
        return

    try:
        eid = int(input("\nEnter Extension ID: ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    ext = next((e for e in data["extensions"] if e["extension_id"] == eid), None)
    if not ext:
        print("[ERROR] Extension request not found.")
        return

    if ext["status"] != "Menunggu Persetujuan":
        print("[ERROR] This request has already been processed.")
        return

    if approve:
        ext["status"] = "Disetujui"
        debt = next((d for d in data["debts"] if d["debt_id"] == ext["debt_id"]), None)
        if debt:
            debt["due_date"] = ext["requested_due_date"]
            check_debt_status(debt)
        if save_data(data):
            print("[SUCCESS] Extension request approved.")
    else:
        ext["status"] = "Ditolak"
        if save_data(data):
            print("[SUCCESS] Extension request rejected.")


def manage_extension():
    while True:
        print("\n========================================")
        print("       MANAGE EXTENSION REQUESTS")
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
