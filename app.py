from flask import Flask, render_template, request, redirect, session, flash
import bcrypt
import mysql.connector

app = Flask(__name__)
app.secret_key = "screat321#"  # Ganti dengan secret key yang aman

# Koneksi MySQL
import os

db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = db.cursor()


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # hash password
        hash_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

        sql = """
        INSERT INTO users (username, password)
        VALUES (%s, %s)
        """

        value = (username, hash_password.decode("utf-8"))

        cursor.execute(sql, value)

        db.commit()

        flash("Registrasi berhasil! Silakan login.", "success")

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        sql = "SELECT * FROM users WHERE username=%s"

        value = (username,)

        cursor.execute(sql, value)

        user = cursor.fetchone()

        if user:

            check_password = bcrypt.checkpw(
                password.encode("utf-8"), user[2].encode("utf-8")
            )

            #             if check_password:

            #     session["login"] = True
            #     session["username"] = user[1]

            #     flash("Login berhasil!", "success")

            #     return redirect("/")

            # flash("Username atau password salah!", "danger")

            # return redirect("/login")

            if check_password:

                session["login"] = True
                session["username"] = user[1]

                return redirect("/")
        flash("Username atau password salah!", "danger")
        return redirect("/login")

    return render_template("login.html")


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# Home
@app.route("/")
def index():

    # cek login
    if "login" not in session:
        return redirect("/login")

    cursor.execute("SELECT * FROM siswa")

    data = cursor.fetchall()

    return render_template("index.html", siswa=data, username=session["username"])


# Tambah siswa
@app.route("/tambah", methods=["POST"])
def tambah():
    nama = request.form["nama"]
    umur = request.form["umur"]

    sql = "INSERT INTO siswa (nama, umur) VALUES (%s, %s)"
    value = (nama, umur)

    cursor.execute(sql, value)
    db.commit()

    return redirect("/")


# Form edit
@app.route("/edit/<int:id>")
def edit(id):
    sql = "SELECT * FROM siswa WHERE id = %s"
    value = (id,)

    cursor.execute(sql, value)

    siswa = cursor.fetchone()

    return render_template("edit.html", siswa=siswa)


# Proses update
@app.route("/update/<int:id>", methods=["POST"])
def update(id):
    nama = request.form["nama"]
    umur = request.form["umur"]

    sql = "UPDATE siswa SET nama=%s, umur=%s WHERE id=%s"

    value = (nama, umur, id)

    cursor.execute(sql, value)

    db.commit()

    return redirect("/")


# Hapus siswa
@app.route("/hapus/<int:id>")
def hapus(id):
    sql = "DELETE FROM siswa WHERE id = %s"
    value = (id,)

    cursor.execute(sql, value)
    db.commit()

    return redirect("/")


import os

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port
    )