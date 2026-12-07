
from config.database import create_connection

connection = create_connection()

if connection is None:
    print("Database connection failed.")
else:
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT username, role FROM users"
        )

        users = cursor.fetchall()

        print("\nREGISTERED USERS")
        print("================")

        for user in users:
            print("Username:", user[0])
            print("Role:", user[1])
            print("----------------")

    except Exception as error:
        print("Error:", error)

    finally:
        cursor.close()
        connection.close()
