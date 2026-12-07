
from config.database import create_connection

connection = create_connection()

if connection:
    print("Database test successful!")
    connection.close()
    print("Database connection closed.")
else:
    print("Please check your MySQL configuration.")
