from typing import get_args

from flask_wtf import FlaskForm
from wtforms import FloatField, IntegerField, PasswordField, SelectField, StringField, SubmitField
from wtforms.fields.choices import SelectChoice
from wtforms.validators import DataRequired, EqualTo, InputRequired, Length, NumberRange

from fuel_consumption import domain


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


class PredictionForm(FlaskForm):
    cylinders = SelectField(
        "Число цилиндров",
        choices=[SelectChoice(value="", label="Выберите число цилиндров")]
        + [SelectChoice(value=str(n), label=str(n)) for n in get_args(domain.CylinderCount)],
        coerce=lambda value: int(value) if value else None,
        validators=[InputRequired(message="Выберите число цилиндров.")],
    )
    horsepower = FloatField(
        f"Мощность, л. с. ({domain.MIN_HP}–{domain.MAX_HP})",
        validators=[
            InputRequired(message="Введите мощность двигателя."),
            NumberRange(
                min=domain.MIN_HP,
                max=domain.MAX_HP,
                message="Допустимая мощность от %(min)s до %(max)s л. с.",
            ),
        ],
    )
    weight_kg = FloatField(
        f"Масса, кг ({domain.MIN_WEIGHT_KG}–{domain.MAX_WEIGHT_KG})",
        validators=[
            InputRequired(message="Введите массу автомобиля."),
            NumberRange(
                min=domain.MIN_WEIGHT_KG,
                max=domain.MAX_WEIGHT_KG,
                message="Допустимая масса от %(min)s до %(max)s кг.",
            ),
        ],
    )
    model_year = IntegerField(
        f"Модельный год ({domain.MIN_YEAR}–{domain.MAX_YEAR})",
        validators=[
            InputRequired(message="Введите модельный год."),
            NumberRange(
                min=domain.MIN_YEAR,
                max=domain.MAX_YEAR,
                message="Введите год от %(min)s до %(max)s.",
            ),
        ],
    )
    submit = SubmitField("Рассчитать расход")
