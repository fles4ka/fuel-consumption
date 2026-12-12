import logging
import os

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, session, url_for
from flask_wtf import FlaskForm
from requests.exceptions import RequestException
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.wrappers import Response

from fuel_consumption.infrastructure.database import create_database_engine
from fuel_consumption.infrastructure.ml_client import FuelApiClient
from fuel_consumption.infrastructure.prediction_repository import (
    PostgresPredictionRepository,
)
from fuel_consumption.infrastructure.user_repository import PostgresUserRepository
from fuel_consumption.services import LoginService, RegistrationService
from fuel_consumption.web.forms import LoginForm, PredictionForm, RegistrationForm


def create_app() -> Flask:
    load_dotenv()
    app = Flask(__name__)
    app.logger.setLevel(logging.INFO)
    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

    engine = create_database_engine()
    users = PostgresUserRepository(engine)
    predictions = PostgresPredictionRepository(engine)

    registration = RegistrationService(users, generate_password_hash)
    login_service = LoginService(users, check_password_hash)
    ml_client = FuelApiClient(os.getenv("ML_API_URL", "http://127.0.0.1:8000"))

    @app.route("/register", methods=["GET", "POST"])
    def register() -> str | Response:
        form = RegistrationForm()

        if form.validate_on_submit():
            assert form.username.data is not None and form.password.data is not None
            if registration.register(form.username.data, form.password.data):
                flash("Регистрация прошла успешно. Теперь можно войти.", "success")
                return redirect(url_for("login"))

            flash("Этот логин уже занят.", "warning")

        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login() -> str | Response:
        form = LoginForm()

        if form.validate_on_submit():
            assert form.username.data is not None and form.password.data is not None
            user_id = login_service.authenticate(
                form.username.data,
                form.password.data,
            )
            if user_id is not None:
                session.clear()
                session["user_id"] = user_id
                session["username"] = form.username.data.strip()
                return redirect(url_for("dashboard"))

            flash("Неверный логин или пароль.", "danger")

        return render_template("login.html", form=form)

    @app.route("/", methods=["GET", "POST"])
    def dashboard() -> str | Response:
        if "user_id" not in session:
            return redirect(url_for("login"))

        last_result = session.pop("last_result", None)
        form = PredictionForm(data=last_result["inputs"] if last_result else {})
        prediction = last_result["prediction"] if last_result else None

        if form.validate_on_submit():
            cylinders = form.cylinders.data
            horsepower = form.horsepower.data
            weight_kg = form.weight_kg.data
            model_year = form.model_year.data

            assert cylinders is not None and horsepower is not None
            assert weight_kg is not None and model_year is not None

            inputs: dict[str, int | float] = {
                "cylinders": cylinders,
                "horsepower": horsepower,
                "weight_kg": weight_kg,
                "model_year": model_year,
            }

            try:
                prediction = ml_client.predict(
                    cylinders=cylinders,
                    horsepower=horsepower,
                    weight_kg=weight_kg,
                    model_year=model_year,
                )
            except RequestException:
                app.logger.exception("Ошибка запроса к ML API")
                flash("Не удалось получить прогноз. Попробуйте ещё раз.", "danger")
            else:
                try:
                    predictions.save(session["user_id"], inputs, prediction)
                except SQLAlchemyError:
                    app.logger.exception("Ошибка сохранения прогноза")
                    flash("Прогноз рассчитан, но сохранить его не удалось.", "warning")
                else:
                    session["last_result"] = {
                        "inputs": inputs,
                        "prediction": prediction,
                    }
                    app.logger.info(
                        "Прогноз сохранён: user_id=%s, расход=%.2f л/100 км",
                        session["user_id"],
                        prediction,
                    )
                    flash("Прогноз сохранён в истории.", "success")
                    return redirect(url_for("dashboard"))

        return render_template(
            "dashboard.html",
            form=form,
            prediction=prediction,
            logout_form=FlaskForm(),
        )

    @app.post("/logout")
    def logout() -> Response:
        form = FlaskForm()
        if form.validate_on_submit():
            session.clear()
            flash("Вы вышли из аккаунта.", "success")
        else:
            flash("Не удалось подтвердить выход. Попробуйте ещё раз.", "warning")

        return redirect(url_for("dashboard"))

    @app.get("/history")
    def history() -> str | Response:
        if "user_id" not in session:
            return redirect(url_for("login"))

        records = predictions.list_for_user(session["user_id"])
        return render_template("history.html", records=records)

    return app
