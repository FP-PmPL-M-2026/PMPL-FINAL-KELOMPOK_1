from database import init_database, pause
from login import login, logout
from customers import manage_customers
from debts import manage_debts, set_due_date, view_debts, view_due_date
from payments import manage_payments
from extensions import request_extension, view_extension_status, manage_extension
from reports import (
    show_admin_dashboard_summary,
    show_customer_dashboard_summary,
    show_history,
    generate_report,
)


def admin_menu():
    while True:
        print("\n========================================")
        print("             ADMIN DASHBOARD")
        print("========================================\n")
        show_admin_dashboard_summary()
        print("\n----------------------------------------")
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
            pause()
        elif choice == "0":
            logout()
            break
        else:
            print("[ERROR] Menu selection is not valid.")


def customer_menu(user: dict):
    id_pelanggan = user["id_pelanggan"]
    nama_pelanggan = user["nama_pelanggan"] or user["username"]

    while True:
        print("\n========================================")
        print("           CUSTOMER DASHBOARD")
        print("========================================\n")
        show_customer_dashboard_summary(id_pelanggan, nama_pelanggan)
        print("\n----------------------------------------")
        print("1. View My Debt")
        print("2. View Due Date")
        print("3. View Transaction History")
        print("4. Request Due Date Extension")
        print("5. View Extension Status")
        print("0. Logout")
        print("----------------------------------------")
        choice = input("Select Menu: ").strip()

        if choice == "1":
            view_debts(id_pelanggan=id_pelanggan)
            pause()
        elif choice == "2":
            view_due_date(id_pelanggan)
            pause()
        elif choice == "3":
            show_history(id_pelanggan=id_pelanggan)
            pause()
        elif choice == "4":
            request_extension(id_pelanggan)
            pause()
        elif choice == "5":
            view_extension_status(id_pelanggan)
            pause()
        elif choice == "0":
            logout()
            break
        else:
            print("[ERROR] Menu selection is not valid.")


def main_menu():
    init_database()
    while True:
        print("\n========================================")
        print("       BONGUS - BAGUS JAYA")
        print("       CASH MANAGEMENT SYSTEM")
        print("========================================\n")
        print("1. Login")
        print("0. Exit\n")
        print("========================================")
        choice = input("Select Menu: ").strip()

        if choice == "1":
            user = login()
            if user:
                if user["role"] == "Admin":
                    admin_menu()
                elif user["role"] == "Pelanggan":
                    customer_menu(user)
        elif choice == "0":
            print("Terima kasih telah menggunakan BONGUS.")
            break
        else:
            print("[ERROR] Menu selection is not valid.")


if __name__ == "__main__":
    main_menu()
