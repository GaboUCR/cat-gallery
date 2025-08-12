from flask import Flask, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "secret"  # para sesiones
users = {"admin": "1234"}

@app.route("/")
def home():
    if "user" in session:
        return f"Welcome {session['user']}!"
    return '<a href="/login">Login</a>'

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u, p = request.form["username"], request.form["password"]
        if users.get(u) == p:
            session["user"] = u
            return redirect(url_for("home"))
        return "Invalid credentials"
    return """
        <form method="post">
            <input name="username">
            <input name="password" type="password">
            <button>Login</button>
        </form>
    """

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
