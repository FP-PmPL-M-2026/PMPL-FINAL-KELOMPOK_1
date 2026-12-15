from mysql.connector import Error
from database import get_connection, hash_password


def login() -> dict | None:
    print("========================================")
    print("                 LOGIN")
    print("========================================")
    print("[1] Login")
    print("[0] Back")
    print("----------------------------------------")
    choice = input("Select Menu: ").strip()

    if choice == "0":
        return None
    if choice != "1":
        print("[ERROR] Menu selection is not valid.")
        return None

    username = input("Username : ").strip()
    password = input("Password : ").strip()

    if not username or not password:
        print("[ERROR] Field cannot be blank.")
        return None
    
    hashed = hash_password(password)

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT u.id_user, u.username, u.role, p.id_pelanggan, p.nama_pelanggan
            FROM users u
            LEFT JOIN pelanggan p ON u.id_user = p.id_user
            WHERE u.username = %s AND u.password = %s
            """,
            (username, hashed),
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            print("[SUCCESS] Login successful.")
            return user

        print("[ERROR] Username or password is incorrect.")
        return None
    except Error:
        print("[ERROR] Data file could not be accessed.")
        return None


def logout() -> None:
    print("[SUCCESS] Logout successful.")
