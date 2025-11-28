import psycopg2
import csv

# --- DB CONFIG: change dbname if needed ---
DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "dbname": "lab10",   
    "user": "arina",
    "password": ""       
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def init_db():
    """Create phonebook table if it does not exist."""
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS phonebook (
        id         SERIAL PRIMARY KEY,
        first_name VARCHAR(50) NOT NULL,
        last_name  VARCHAR(50),
        phone      VARCHAR(20) NOT NULL UNIQUE
    );
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(create_table_sql)
        conn.commit()


# ---------- 2. INSERTING DATA ----------

def insert_from_console():
    """Insert one contact entered from console."""
    first_name = input("First name: ").strip()
    last_name = input("Last name (optional): ").strip() or None
    phone = input("Phone: ").strip()

    sql = """
        INSERT INTO phonebook (first_name, last_name, phone)
        VALUES (%s, %s, %s)
        ON CONFLICT (phone) DO UPDATE
        SET first_name = EXCLUDED.first_name,
            last_name  = EXCLUDED.last_name;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (first_name, last_name, phone))
        conn.commit()
    print("Saved.\n")


def insert_from_csv(path):
    """
    Insert contacts from CSV file.

    Expected columns (header row):
    first_name,last_name,phone
    """
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        print("CSV file is empty.")
        return

    sql = """
        INSERT INTO phonebook (first_name, last_name, phone)
        VALUES (%s, %s, %s)
        ON CONFLICT (phone) DO UPDATE
        SET first_name = EXCLUDED.first_name,
            last_name  = EXCLUDED.last_name;
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            for row in rows:
                cur.execute(
                    sql,
                    (
                        row.get("first_name"),
                        row.get("last_name") or None,
                        row.get("phone"),
                    ),
                )
        conn.commit()
    print(f"Imported {len(rows)} contacts from CSV.\n")


# ---------- 3. UPDATING DATA ----------

def update_contact():
    """
    Update first name or phone by existing phone or username.
    """
    print("Update by:")
    print("1) phone")
    print("2) first name")
    choice = input("Your choice: ").strip()

    if choice == "1":
        old_phone = input("Current phone: ").strip()
        new_phone = input("New phone (or press Enter to keep): ").strip() or None
        new_name = input("New first name (or press Enter to keep): ").strip() or None

        with get_connection() as conn:
            with conn.cursor() as cur:
                if new_phone:
                    cur.execute(
                        "UPDATE phonebook SET phone = %s WHERE phone = %s",
                        (new_phone, old_phone),
                    )
                if new_name:
                    cur.execute(
                        "UPDATE phonebook SET first_name = %s WHERE phone = %s",
                        (new_name, new_phone or old_phone),
                    )
            conn.commit()
        print("Updated.\n")

    elif choice == "2":
        old_name = input("Current first name: ").strip()
        new_name = input("New first name (or press Enter to keep): ").strip() or None
        new_phone = input("New phone (or press Enter to keep): ").strip() or None

        with get_connection() as conn:
            with conn.cursor() as cur:
                if new_name:
                    cur.execute(
                        "UPDATE phonebook SET first_name = %s WHERE first_name = %s",
                        (new_name, old_name),
                    )
                if new_phone:
                    cur.execute(
                        "UPDATE phonebook SET phone = %s WHERE first_name = %s",
                        (new_phone, new_name or old_name),
                    )
            conn.commit()
        print("Updated.\n")

    else:
        print("Invalid choice.\n")


# ---------- 4. QUERYING DATA ----------

def query_contacts():
    print("Query options:")
    print("1) Show all")
    print("2) Filter by first name")
    print("3) Filter by phone prefix (starts with)")
    choice = input("Your choice: ").strip()

    sql = "SELECT id, first_name, last_name, phone FROM phonebook"
    params = ()

    if choice == "2":
        name = input("First name: ").strip()
        sql += " WHERE first_name = %s"
        params = (name,)
    elif choice == "3":
        prefix = input("Phone starts with: ").strip() + "%"
        sql += " WHERE phone LIKE %s"
        params = (prefix,)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()

    if not rows:
        print("No results.\n")
        return

    print("\nResults:")
    for r in rows:
        _id, fn, ln, ph = r
        print(f"{_id}. {fn} {ln or ''} — {ph}")
    print()


# ---------- 5. DELETING DATA ----------

def delete_contact():
    print("Delete by:")
    print("1) username (first name)")
    print("2) phone")
    choice = input("Your choice: ").strip()

    if choice == "1":
        name = input("First name: ").strip()
        sql = "DELETE FROM phonebook WHERE first_name = %s"
        params = (name,)
    elif choice == "2":
        phone = input("Phone: ").strip()
        sql = "DELETE FROM phonebook WHERE phone = %s"
        params = (phone,)
    else:
        print("Invalid choice.\n")
        return

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()

    print("Deleted (if such record existed).\n")


# ---------- MENU LOOP ----------

def main():
    init_db()
    while True:
        print("=== PHONEBOOK MENU ===")
        print("1) Insert from console")
        print("2) Insert from CSV")
        print("3) Update contact")
        print("4) Query contacts")
        print("5) Delete contact")
        print("0) Exit")
        choice = input("Choose option: ").strip()

        if choice == "1":
            insert_from_console()
        elif choice == "2":
            path = input("Path to CSV file: ").strip()
            insert_from_csv(path)
        elif choice == "3":
            update_contact()
        elif choice == "4":
            query_contacts()
        elif choice == "5":
            delete_contact()
        elif choice == "0":
            print("Bye!")
            break
        else:
            print("Invalid option.\n")


if __name__ == "__main__":
    main()

