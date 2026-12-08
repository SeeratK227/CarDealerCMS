
from flask import Flask, render_template, request, redirect, url_for
from db import get_connection

app = Flask(__name__)


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/")
def dashboard():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM CUSTOMER")
    total_customers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM CAR")
    total_vehicles = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM SALE")
    total_sales = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM APPOINTMENT")
    total_appointments = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        total_customers=total_customers,
        total_vehicles=total_vehicles,
        total_sales=total_sales,
        total_appointments=total_appointments
    )


# ==========================================
# CUSTOMER MANAGEMENT
# INSERT, SEARCH AND UPDATE
# ==========================================

@app.route("/customers", methods=["GET", "POST"])
def customers():

    connection = get_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        action = request.form.get("action")

        if action == "add":

            cursor.execute("""
                SELECT NVL(MAX(CUSTOMERID), 0) + 1
                FROM CUSTOMER
            """)

            new_customer_id = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO CUSTOMER (
                    CUSTOMERID,
                    FIRSTNAME,
                    LASTNAME,
                    STREET,
                    CITY,
                    STATE,
                    ZIP,
                    EMAIL
                )
                VALUES (
                    :customer_id,
                    :firstname,
                    :lastname,
                    :street,
                    :city,
                    :state,
                    :zip,
                    :email
                )
            """, {
                "customer_id": new_customer_id,
                "firstname": request.form.get("firstname"),
                "lastname": request.form.get("lastname"),
                "street": request.form.get("street"),
                "city": request.form.get("city"),
                "state": request.form.get("state"),
                "zip": request.form.get("zip"),
                "email": request.form.get("email")
            })

            connection.commit()

        elif action == "update":

            cursor.execute("""
                UPDATE CUSTOMER
                SET
                    FIRSTNAME = :firstname,
                    LASTNAME = :lastname,
                    STREET = :street,
                    CITY = :city,
                    STATE = :state,
                    ZIP = :zip,
                    EMAIL = :email
                WHERE CUSTOMERID = :customer_id
            """, {
                "firstname": request.form.get("firstname"),
                "lastname": request.form.get("lastname"),
                "street": request.form.get("street"),
                "city": request.form.get("city"),
                "state": request.form.get("state"),
                "zip": request.form.get("zip"),
                "email": request.form.get("email"),
                "customer_id": request.form.get("customerid")
            })

            connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("customers"))

    search_query = request.args.get("search", "").strip()

    search_sql = """
        SELECT
            CUSTOMERID,
            FIRSTNAME,
            LASTNAME,
            STREET,
            CITY,
            STATE,
            ZIP,
            EMAIL
        FROM CUSTOMER
    """

    if search_query:
        search_sql += """
            WHERE
                TO_CHAR(CUSTOMERID) LIKE :search
                OR UPPER(FIRSTNAME) LIKE UPPER(:search)
                OR UPPER(LASTNAME) LIKE UPPER(:search)
                OR UPPER(EMAIL) LIKE UPPER(:search)
        """

        cursor.execute(search_sql, {
            "search": f"%{search_query}%"
        })
    else:
        cursor.execute(search_sql)

    customers_data = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "customers.html",
        customers=customers_data,
        search_query=search_query
    )


# ==========================================
# VEHICLE MANAGEMENT
# INSERT, SEARCH AND UPDATE
# ==========================================

@app.route("/vehicles", methods=["GET", "POST"])
def vehicles():

    connection = get_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        action = request.form.get("action")

        if action == "add":

            cursor.execute("""
                INSERT INTO CAR (
                    VIN,
                    COLOR,
                    CARTYPEID
                )
                VALUES (
                    :vin,
                    :color,
                    :cartypeid
                )
            """, {
                "vin": request.form.get("vin"),
                "color": request.form.get("color"),
                "cartypeid": request.form.get("cartypeid")
            })

            connection.commit()

        elif action == "update":

            cursor.execute("""
                UPDATE CAR
                SET
                    COLOR = :color,
                    CARTYPEID = :cartypeid
                WHERE VIN = :vin
            """, {
                "color": request.form.get("color"),
                "cartypeid": request.form.get("cartypeid"),
                "vin": request.form.get("vin")
            })

            connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("vehicles"))

    search_query = request.args.get("search", "").strip()

    search_sql = """
        SELECT
            C.VIN,
            C.COLOR,
            CT.MAKE,
            CT.MODEL,
            CT.YEAR,
            C.CARTYPEID
        FROM CAR C
        JOIN CAR_TYPE CT
            ON C.CARTYPEID = CT.CARTYPEID
    """

    if search_query:
        search_sql += """
            WHERE
                UPPER(C.VIN) LIKE UPPER(:search)
                OR UPPER(C.COLOR) LIKE UPPER(:search)
                OR UPPER(CT.MAKE) LIKE UPPER(:search)
                OR UPPER(CT.MODEL) LIKE UPPER(:search)
                OR TO_CHAR(CT.YEAR) LIKE :search
        """

        cursor.execute(search_sql, {
            "search": f"%{search_query}%"
        })
    else:
        cursor.execute(search_sql)

    vehicles_data = cursor.fetchall()

    cursor.execute("""
        SELECT CARTYPEID, MAKE, MODEL, YEAR
        FROM CAR_TYPE
        ORDER BY MAKE, MODEL
    """)

    car_types = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "vehicles.html",
        vehicles=vehicles_data,
        car_types=car_types,
        search_query=search_query
    )


# ==========================================
# CAR SALES MANAGEMENT
# INSERT, SEARCH AND UPDATE
# ==========================================

@app.route("/sales", methods=["GET", "POST"])
def sales():

    connection = get_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        action = request.form.get("action")

        # INSERT NEW SALE
        if action == "add":

            cursor.execute("""
                SELECT NVL(MAX(SALEID), 0) + 1
                FROM SALE
            """)

            new_sale_id = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO SALE (
                    SALEID,
                    SALEDATE,
                    SOLDPRICE,
                    DEALERCOST,
                    CUSTOMERID,
                    VIN
                )
                VALUES (
                    :sale_id,
                    TO_DATE(:sale_date, 'YYYY-MM-DD'),
                    :sold_price,
                    :dealer_cost,
                    :customer_id,
                    :vin
                )
            """, {
                "sale_id": new_sale_id,
                "sale_date": request.form.get("saledate"),
                "sold_price": request.form.get("soldprice"),
                "dealer_cost": request.form.get("dealercost"),
                "customer_id": request.form.get("customerid"),
                "vin": request.form.get("vin")
            })

            connection.commit()

        # UPDATE EXISTING SALE
        elif action == "update":

            cursor.execute("""
                UPDATE SALE
                SET
                    SALEDATE = TO_DATE(:sale_date, 'YYYY-MM-DD'),
                    SOLDPRICE = :sold_price,
                    DEALERCOST = :dealer_cost,
                    CUSTOMERID = :customer_id,
                    VIN = :vin
                WHERE SALEID = :sale_id
            """, {
                "sale_date": request.form.get("saledate"),
                "sold_price": request.form.get("soldprice"),
                "dealer_cost": request.form.get("dealercost"),
                "customer_id": request.form.get("customerid"),
                "vin": request.form.get("vin"),
                "sale_id": request.form.get("saleid")
            })

            connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("sales"))

    # SEARCH SALES
    search_query = request.args.get("search", "").strip()

    search_sql = """
        SELECT
            S.SALEID,
            S.SALEDATE,
            C.FIRSTNAME,
            C.LASTNAME,
            S.VIN,
            CT.MAKE,
            CT.MODEL,
            S.SOLDPRICE,
            S.DEALERCOST,
            S.CUSTOMERID
        FROM SALE S
        JOIN CUSTOMER C
            ON S.CUSTOMERID = C.CUSTOMERID
        JOIN CAR V
            ON S.VIN = V.VIN
        JOIN CAR_TYPE CT
            ON V.CARTYPEID = CT.CARTYPEID
    """

    if search_query:

        search_sql += """
            WHERE
                TO_CHAR(S.SALEID) LIKE :search
                OR UPPER(C.FIRSTNAME) LIKE UPPER(:search)
                OR UPPER(C.LASTNAME) LIKE UPPER(:search)
                OR UPPER(S.VIN) LIKE UPPER(:search)
                OR UPPER(CT.MAKE) LIKE UPPER(:search)
                OR UPPER(CT.MODEL) LIKE UPPER(:search)
        """

        search_sql += " ORDER BY S.SALEDATE DESC"

        cursor.execute(search_sql, {
            "search": f"%{search_query}%"
        })

    else:

        search_sql += " ORDER BY S.SALEDATE DESC"
        cursor.execute(search_sql)

    sales_data = cursor.fetchall()

    # GET CUSTOMERS FOR DROPDOWN
    cursor.execute("""
        SELECT CUSTOMERID, FIRSTNAME, LASTNAME
        FROM CUSTOMER
        ORDER BY FIRSTNAME
    """)

    customers_list = cursor.fetchall()

    # GET VEHICLES FOR DROPDOWN
    cursor.execute("""
        SELECT VIN
        FROM CAR
        ORDER BY VIN
    """)

    vehicles_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "sales.html",
        sales=sales_data,
        customers=customers_list,
        vehicles=vehicles_list,
        search_query=search_query
    )


# ==========================================
# APPOINTMENT MANAGEMENT
# CURRENTLY: VIEW AND SEARCH
# ==========================================

@app.route("/appointments")
def appointments():

    connection = get_connection()
    cursor = connection.cursor()

    search_query = request.args.get("search", "").strip()

    search_sql = """
        SELECT
            A.APPOINTMENTID,
            A.SCHEDULEDDATETIME,
            A.ESTIMATEDHOURS,
            C.FIRSTNAME,
            C.LASTNAME,
            A.VIN,
            CT.MAKE,
            CT.MODEL,
            SP.PACKAGENAME,
            A.DROPOFFTIME,
            A.PICKUPTIME
        FROM APPOINTMENT A
        JOIN CUSTOMER C
            ON A.CUSTOMERID = C.CUSTOMERID
        JOIN CAR V
            ON A.VIN = V.VIN
        JOIN CAR_TYPE CT
            ON V.CARTYPEID = CT.CARTYPEID
        LEFT JOIN SERVICE_PACKAGE SP
            ON A.PACKAGEID = SP.PACKAGEID
    """

    if search_query:
        search_sql += """
            WHERE
                TO_CHAR(A.APPOINTMENTID) LIKE :search
                OR UPPER(C.FIRSTNAME) LIKE UPPER(:search)
                OR UPPER(C.LASTNAME) LIKE UPPER(:search)
                OR UPPER(A.VIN) LIKE UPPER(:search)
                OR UPPER(CT.MAKE) LIKE UPPER(:search)
                OR UPPER(CT.MODEL) LIKE UPPER(:search)
                OR UPPER(SP.PACKAGENAME) LIKE UPPER(:search)
        """

        cursor.execute(search_sql + " ORDER BY A.SCHEDULEDDATETIME", {
            "search": f"%{search_query}%"
        })
    else:
        cursor.execute(search_sql + " ORDER BY A.SCHEDULEDDATETIME")

    appointments_data = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "appointments.html",
        appointments=appointments_data,
        search_query=search_query
    )


# ==========================================
# SERVICE MANAGEMENT
# CURRENTLY: VIEW AND SEARCH
# ==========================================

@app.route("/services")
def services():

    connection = get_connection()
    cursor = connection.cursor()

    search_query = request.args.get("search", "").strip()

    # SERVICE PACKAGES
    package_sql = """
        SELECT
            SP.PACKAGEID,
            SP.PACKAGENAME,
            SP.CARAGE,
            PI.ITEMNO,
            PI.QUANTITY,
            SI.ITEMNAME,
            SI.STDLABORHOURS
        FROM SERVICE_PACKAGE SP
        LEFT JOIN PACKAGE_ITEM PI
            ON SP.PACKAGEID = PI.PACKAGEID
        LEFT JOIN SERVICE_ITEM SI
            ON PI.ITEMNO = SI.ITEMNO
    """

    if search_query:
        package_sql += """
            WHERE
                UPPER(SP.PACKAGENAME) LIKE UPPER(:search)
                OR UPPER(SI.ITEMNAME) LIKE UPPER(:search)
                OR TO_CHAR(SP.PACKAGEID) LIKE :search
                OR TO_CHAR(PI.ITEMNO) LIKE :search
        """

        cursor.execute(package_sql + " ORDER BY SP.PACKAGEID", {
            "search": f"%{search_query}%"
        })
    else:
        cursor.execute(package_sql + " ORDER BY SP.PACKAGEID")

    packages_data = cursor.fetchall()

    # SERVICE ITEM CATALOG
    item_sql = """
        SELECT
            SI.ITEMNO,
            SI.ITEMNAME,
            SI.STDLABORHOURS,
            P.PARTPRICE
        FROM SERVICE_ITEM SI
        LEFT JOIN PART P
            ON SI.ITEMNO = P.ITEMNO
    """

    if search_query:
        item_sql += """
            WHERE
                UPPER(SI.ITEMNAME) LIKE UPPER(:search)
                OR TO_CHAR(SI.ITEMNO) LIKE :search
        """

        cursor.execute(item_sql + " ORDER BY SI.ITEMNO", {
            "search": f"%{search_query}%"
        })
    else:
        cursor.execute(item_sql + " ORDER BY SI.ITEMNO")

    service_items = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "services.html",
        packages=packages_data,
        service_items=service_items,
        search_query=search_query
    )


# ==========================================
# SALES REPORTS
# ==========================================

@app.route("/reports")
def reports():

    connection = get_connection()
    cursor = connection.cursor()

    # SALES SUMMARY
    cursor.execute("""
        SELECT
            COUNT(*),
            NVL(SUM(SOLDPRICE), 0),
            NVL(SUM(DEALERCOST), 0),
            NVL(SUM(SOLDPRICE - DEALERCOST), 0)
        FROM SALE
    """)

    summary = cursor.fetchone()

    # SALES BY VEHICLE TYPE
    cursor.execute("""
        SELECT
            CT.MAKE,
            CT.MODEL,
            COUNT(S.SALEID),
            NVL(SUM(S.SOLDPRICE), 0),
            NVL(SUM(S.SOLDPRICE - S.DEALERCOST), 0)
        FROM CAR_TYPE CT
        JOIN CAR C
            ON CT.CARTYPEID = C.CARTYPEID
        LEFT JOIN SALE S
            ON C.VIN = S.VIN
        GROUP BY CT.MAKE, CT.MODEL
        ORDER BY CT.MAKE, CT.MODEL
    """)

    sales_by_vehicle = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "reports.html",
        summary=summary,
        sales_by_vehicle=sales_by_vehicle
    )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
