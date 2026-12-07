from db import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT COLUMN_NAME, DATA_TYPE
    FROM USER_TAB_COLUMNS
    WHERE TABLE_NAME = 'CAR_TYPE'
    ORDER BY COLUMN_ID
""")

print("CAR_TYPE TABLE COLUMNS:")

for column in cursor.fetchall():
    print(column)

cursor.execute("SELECT * FROM CAR_TYPE")
print("\nCAR TYPE RECORDS:")

for record in cursor.fetchall():
    print(record)

cursor.close()
connection.close()