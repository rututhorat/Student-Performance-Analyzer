
from config.database import create_connection


def create_users_table():

    connection = create_connection()

    if connection is None:
        print("Database connection failed.")
        return

    cursor = connection.cursor()

    try:

        query = """
        CREATE TABLE IF NOT EXISTS users (
            user_id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            role ENUM('admin', 'teacher') NOT NULL DEFAULT 'teacher',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """

        cursor.execute(query)
        connection.commit()

        print("Users table created successfully!")

    except Exception as error:

        connection.rollback()
        print("Error:", error)

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    create_users_table()
