from storage import load_data, format_rupiah, pause
from login import login, logout
from customers import manage_customers
from debts import manage_debts, set_due_date, view_customer_debt_detail
from payments import manage_payments
from extensions import manage_extension, request_extension, view_customer_extensions
from reports import get_admin_summary, get_customer_summary, show_history, generate_report


def admin_menu():
    while True:
        summary = get_admin_summary()
        print("\n========================================")
        print("             ADMIN DASHBOARD")
        print("========================================")
        print(f"Total Customers       : {summary['total_customers']}")
        print(f"Total Receivables     : {format_rupiah(summary['total_receivables'])}")
        print(f"Unpaid Debts          : {summary['unpaid_debts']}")
        print(f"Overdue Customers     : {summary['overdue_customers']}")
        print("----------------------------------------")
        print("1. Manage Customers")
        print("2. Manage Debts")
        print("3. Manage Payments")
        print("4. Manage Due Dates")
        print("5. Manage Extensions")
        print("6. Transaction History")
        print("7. Debt Reports")
        print("0. Logout")
        print("----------------------------------------")
        choice = input("Select Menu: ").strip()

        if choice == "1":
            manage_customers()
        elif choice == "2":
            manage_debts()
        elif choice == "3":
            manage_payments()
        elif choice == "4":
            set_due_date()
            pause()
        elif choice == "5":
            manage_extension()
        elif choice == "6":
            show_history()
            pause()
        elif choice == "7":
            generate_report()
        elif choice == "0":
            logout()
            break
        else:
            print("[ERROR] Menu selection is not valid.")


def customer_menu(user: dict):
    customer_id = user["customer_id"]
    while True:
        summary = get_customer_summary(customer_id)
        print("\n========================================")
        print("           CUSTOMER DASHBOARD")
        print("========================================")
        print(f"Welcome, {summary['name']}!\n")
        print(f"Total Debt       : {format_rupiah(summary['total_debt'])}")
        print(f"Paid Amount      : {format_rupiah(summary['paid_amount'])}")
        print(f"Remaining Debt   : {format_rupiah(summary['remaining_debt'])}")
        print(f"Due Date         : {summary['due_date']}")
        print(f"Debt Status      : {summary['status']}")
        print("----------------------------------------")
        print("1. View My Debt")
        print("2. View Due Date")
        print("3. View Transaction History")
        print("4. Request Due Date Extension")
        print("5. View Extension Status")
        print("0. Logout")
        print("----------------------------------------")
        choice = input("Select Menu: ").strip()

        if choice in ("1", "2"):
            view_customer_debt_detail(customer_id)
            pause()
        elif choice == "3":
            show_history(customer_id)
            pause()
        elif choice == "4":
            request_extension(customer_id)
            pause()
        elif choice == "5":
            view_customer_extensions(customer_id)
            pause()
        elif choice == "0":
            logout()
            break
        else:
            print("[ERROR] Menu selection is not valid.")


def main_menu():
    load_data()  # Pastikan src/data/bongus.json dan akun default admin tersedia
    while True:
        print("\n========================================")
        print("       BONGUS - BAGUS JAYA")
        print("       CASH MANAGEMENT SYSTEM")
        print("========================================")
        print("1. Login")
        print("0. Exit")
        print("========================================")
        choice = input("Select Menu: ").strip()

        if choice == "1":
            user = login()
            if user:
                if user["role"] == "admin":
                    admin_menu()
                elif user["role"] == "customer":
                    customer_menu(user)
        elif choice == "0":
            print("Terima kasih telah menggunakan BONGUS.")
            break
        else:
            print("[ERROR] Menu selection is not valid.")


if __name__ == "__main__":
    main_menu()
