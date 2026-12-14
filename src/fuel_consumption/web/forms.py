from math import isfinite

from flask_wtf import FlaskForm
from wtforms import FloatField, IntegerField, PasswordField, StringField, SubmitField
from wtforms.validators import (
    DataRequired,
    EqualTo,
    InputRequired,
    Length,
    NumberRange,
    ValidationError,
)


class RegistrationForm(FlaskForm):
    username = StringField(
        "Логин",
        validators=[
            DataRequired(message="Введите логин."),
            Length(max=100, message="Логин должен содержать не более 100 символов."),
        ],
    )
    password = PasswordField(
        "Пароль",
        validators=[
            DataRequired(message="Введите пароль."),
            Length(min=8, message="Пароль должен содержать не менее 8 символов."),
        ],
    )
    confirm_password = PasswordField(
        "Повторите пароль",
        validators=[
            DataRequired(message="Повторите пароль."),
            EqualTo("password", message="Пароли не совпадают."),
        ],
    )
    submit = SubmitField("Зарегистрироваться")


class LoginForm(FlaskForm):
    username = StringField(
        "Логин",
        validators=[DataRequired(message="Введите логин.")],
    )
    password = PasswordField(
        "Пароль",
        validators=[DataRequired(message="Введите пароль.")],
    )
    submit = SubmitField("Войти")


def positive_number(form: FlaskForm, field: FloatField) -> None:
    value = field.data
    if value is None or not isfinite(value) or value <= 0:
        raise ValidationError("Введите число больше нуля.")


class PredictionForm(FlaskForm):
    cylinders = IntegerField(
        "Число цилиндров",
        validators=[
            InputRequired(message="Введите число цилиндров."),
            NumberRange(min=1, message="Введите целое число больше нуля."),
        ],
    )
    horsepower = FloatField(
        "Мощность, л. с.",
        render_kw={"min": 0},
        validators=[InputRequired(message="Введите мощность двигателя."), positive_number],
    )
    weight_kg = FloatField(
        "Масса, кг",
        render_kw={"min": 0},
        validators=[InputRequired(message="Введите массу автомобиля."), positive_number],
    )
    model_year = IntegerField(
        "Модельный год",
        validators=[
            InputRequired(message="Введите модельный год."),
            NumberRange(min=1, message="Введите целый год больше нуля."),
        ],
    )
    submit = SubmitField("Рассчитать расход")
