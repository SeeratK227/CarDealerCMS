
from db import get_connection

try:
    connection = get_connection()
    print("Successfully connected to Oracle!")

    cursor = connection.cursor()
    cursor.execute("SELECT 'Oracle connection successful' FROM DUAL")

    result = cursor.fetchone()
    print(result[0])

    cursor.close()
    connection.close()

except Exception as error:
    print("Connection failed:")
    print(error)

