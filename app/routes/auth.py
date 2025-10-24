from flask import Blueprint, render_template, request

bp = Blueprint('auth', __name__)

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if (username == 'admin' and password == 'motdepasse'):
            return render_template("index.html")
    return render_template('auth/login.html')
