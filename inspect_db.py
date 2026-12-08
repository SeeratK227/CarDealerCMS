
from db import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT COLUMN_NAME, DATA_TYPE
    FROM USER_TAB_COLUMNS
    WHERE TABLE_NAME = 'APPOINTMENT'
    ORDER BY COLUMN_ID
""")

print("APPOINTMENT TABLE COLUMNS:")

for column in cursor.fetchall():
    print(column)

cursor.execute("SELECT * FROM APPOINTMENT ORDER BY APPOINTMENTID")

print("\nAPPOINTMENT RECORDS:")

for record in cursor.fetchall():
    print(record)

cursor.close()
connection.close()
