from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User

bp = Blueprint('auth', __name__)

@bp.route("/login", methods=["GET", "POST"])
def login():
    # Si l'utilisateur est déjà connecté, rediriger vers la page d'accueil
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        # Chercher l'utilisateur dans la base de données
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            # Connexion réussie
            login_user(user, remember=True)
            flash(f'Bienvenue {user.username} ! 🎉', 'success')

            # Rediriger vers la page demandée ou la page d'accueil
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.home'))
        else:
            flash('Nom d\'utilisateur ou mot de passe incorrect ❌', 'error')

    return render_template('auth/login.html')

@bp.route("/register", methods=["GET", "POST"])
def register():
    # Si l'utilisateur est déjà connecté, rediriger
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))

    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        # Validation
        if not username or not email or not password:
            flash('Tous les champs sont requis ⚠️', 'error')
            return render_template('auth/register.html')

        if password != confirm_password:
            flash('Les mots de passe ne correspondent pas ⚠️', 'error')
            return render_template('auth/register.html')

        # Vérifier si l'utilisateur existe déjà
        if User.query.filter_by(username=username).first():
            flash('Ce nom d\'utilisateur existe déjà ⚠️', 'error')
            return render_template('auth/register.html')

        if User.query.filter_by(email=email).first():
            flash('Cet email est déjà utilisé ⚠️', 'error')
            return render_template('auth/register.html')

        # Créer le nouvel utilisateur
        new_user = User(username=username, email=email)
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        # Connecter automatiquement l'utilisateur
        login_user(new_user, remember=True)
        flash(f'Bienvenue {username} ! Votre compte a été créé avec succès. 🎉', 'success')

        return redirect(url_for('main.home'))

    return render_template('auth/register.html')

@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash('Vous êtes déconnecté. À bientôt ! 👋', 'info')
    return redirect(url_for('auth.login'))
