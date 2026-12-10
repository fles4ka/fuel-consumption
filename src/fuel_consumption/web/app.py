import os

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, url_for
from werkzeug.security import generate_password_hash
from werkzeug.wrappers import Response

from fuel_consumption.infrastructure.database import create_database_engine
from fuel_consumption.infrastructure.user_repository import PostgresUserRepository
from fuel_consumption.services import RegistrationService
from fuel_consumption.web.forms import RegistrationForm


def create_app() -> Flask:
    load_dotenv()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

    users = PostgresUserRepository(create_database_engine())
    registration = RegistrationService(users, generate_password_hash)

    @app.route("/register", methods=["GET", "POST"])
    def register() -> str | Response:
        form = RegistrationForm()

        if form.validate_on_submit():
            if registration.register(form.username.data, form.password.data):
                flash("Регистрация прошла успешно.", "success")
                return redirect(url_for("register"))

            flash("Этот логин уже занят.", "warning")

        return render_template("register.html", form=form)

    return app