import os

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, session, url_for
from flask_wtf import FlaskForm
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.wrappers import Response

from fuel_consumption.infrastructure.database import create_database_engine
from fuel_consumption.infrastructure.user_repository import PostgresUserRepository
from fuel_consumption.services import LoginService, RegistrationService
from fuel_consumption.web.forms import LoginForm, RegistrationForm


def create_app() -> Flask:
    load_dotenv()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

    users = PostgresUserRepository(create_database_engine())
    registration = RegistrationService(users, generate_password_hash)
    login_service = LoginService(users, check_password_hash)

    @app.route("/register", methods=["GET", "POST"])
    def register() -> str | Response:
        form = RegistrationForm()

        if form.validate_on_submit():
            if registration.register(form.username.data, form.password.data):
                flash("Регистрация прошла успешно. Теперь можно войти.", "success")
                return redirect(url_for("login"))

            flash("Этот логин уже занят.", "warning")

        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login() -> str | Response:
        form = LoginForm()

        if form.validate_on_submit():
            user_id = login_service.authenticate(form.username.data, form.password.data)
            if user_id is not None:
                session.clear()
                session["user_id"] = user_id
                session["username"] = form.username.data.strip()
                return redirect(url_for("dashboard"))

            flash("Неверный логин или пароль.", "danger")

        return render_template("login.html", form=form)

    @app.get("/")
    def dashboard() -> str | Response:
        if "user_id" not in session:
            return redirect(url_for("login"))

        return render_template("dashboard.html", logout_form=FlaskForm())

    @app.post("/logout")
    def logout() -> Response:
        form = FlaskForm()
        if form.validate_on_submit():
            session.clear()
            flash("Вы вышли из аккаунта.", "success")
        else:
            flash("Не удалось подтвердить выход. Попробуйте ещё раз.", "warning")
        return redirect(url_for("dashboard"))

    return app