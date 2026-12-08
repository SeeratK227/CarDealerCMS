from db import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT COLUMN_NAME, DATA_TYPE
    FROM USER_TAB_COLUMNS
    WHERE TABLE_NAME = 'CAR'
    ORDER BY COLUMN_ID
""")

print("CAR TABLE COLUMNS:")

for column in cursor.fetchall():
    print(column)

cursor.execute("SELECT COUNT(*) FROM CAR")
print("Total vehicles:", cursor.fetchone()[0])

cursor.close()
connection.close()
