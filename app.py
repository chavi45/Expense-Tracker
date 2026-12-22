
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db_connection():
    return sqlite3.connect("expenses.db")

def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            category TEXT,
            amount REAL
        )
    """)
    conn.commit()
    conn.close()

create_table()

@app.route("/")
def home():
    search = request.args.get("search", "")

    conn = get_db_connection()

    expenses = conn.execute(
        """SELECT * FROM expenses
           WHERE category LIKE ? OR date LIKE ?
           ORDER BY id DESC""",
        ('%' + search + '%', '%' + search + '%')
    ).fetchall()

    total = conn.execute(
        "SELECT SUM(amount) FROM expenses"
    ).fetchone()[0]

    categories = conn.execute(
        "SELECT COUNT(DISTINCT category) FROM expenses"
    ).fetchone()[0]

    category_summary = conn.execute(
        """SELECT category, SUM(amount)
           FROM expenses
           GROUP BY category
           ORDER BY SUM(amount) DESC"""
    ).fetchall()

    monthly = conn.execute(
        """SELECT
               CASE strftime('%m', date)
                   WHEN '01' THEN 'January'
                   WHEN '02' THEN 'February'
                   WHEN '03' THEN 'March'
                   WHEN '04' THEN 'April'
                   WHEN '05' THEN 'May'
                   WHEN '06' THEN 'June'
                   WHEN '07' THEN 'July'
                   WHEN '08' THEN 'August'
                   WHEN '09' THEN 'September'
                   WHEN '10' THEN 'October'
                   WHEN '11' THEN 'November'
                   WHEN '12' THEN 'December'
               END || ' ' || strftime('%Y', date),
               SUM(amount)
           FROM expenses
           GROUP BY strftime('%Y-%m', date)
           ORDER BY strftime('%Y-%m', date) DESC"""
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        expenses=expenses,
        total=total or 0,
        categories=categories,
        category_summary=category_summary,
        monthly=monthly,
        search=search
    )

@app.route("/add", methods=["POST"])
def add_expense():
    date = request.form["date"]
    category = request.form["category"]
    amount = float(request.form["amount"])

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO expenses (date, category, amount) VALUES (?, ?, ?)",
        (date, category, amount)
    )
    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/delete/<int:id>", methods=["POST"])
def delete_expense(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM expenses WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_expense(id):
    conn = get_db_connection()

    if request.method == "POST":
        date = request.form["date"]
        category = request.form["category"]
        amount = float(request.form["amount"])

        conn.execute(
            """UPDATE expenses
               SET date=?, category=?, amount=?
               WHERE id=?""",
            (date, category, amount, id)
        )

        conn.commit()
        conn.close()
        return redirect("/")

    expense = conn.execute(
        "SELECT * FROM expenses WHERE id=?", (id,)
    ).fetchone()

    conn.close()
    return render_template("edit.html", expense=expense)

if __name__ == "__main__":
    app.run(debug=True)
