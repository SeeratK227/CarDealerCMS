from flask import Flask, render_template
from db import get_connection

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")
@app.route("/vehicles")
def vehicles():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            CAR.VIN,
            CAR.COLOR,
            CAR_TYPE.MAKE,
            CAR_TYPE.MODEL,
            CAR_TYPE.YEAR
        FROM CAR
        JOIN CAR_TYPE
            ON CAR.CARTYPEID = CAR_TYPE.CARTYPEID
        ORDER BY CAR.VIN
    """)

    vehicle_data = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "vehicles.html",
        vehicles=vehicle_data
    )

@app.route("/customers")
def customers():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT CUSTOMERID, FIRSTNAME, LASTNAME,
               STREET, CITY, STATE, ZIP, EMAIL
        FROM CUSTOMER
        ORDER BY CUSTOMERID
    """)

    customer_data = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "customers.html",
        customers=customer_data
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
