import os
import pymysql
from dotenv import load_dotenv

load_dotenv()

try:
    connection = pymysql.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    print("Database connection successful!")

    cursor = connection.cursor()
    cursor.execute("SELECT VERSION()")
    version = cursor.fetchone()

    print("Database version:", version[0])

    cursor.close()
    connection.close()

    print("Connection closed successfully!")

except pymysql.MySQLError as error:
    print("Database connection failed!")
    print("Error:", error)
