from flask_wtf import FlaskForm
from wtforms import FloatField, IntegerField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, EqualTo, InputRequired, Length, NumberRange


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
    cylinders = IntegerField(
        "Число цилиндров",
        validators=[
            InputRequired(message="Введите число цилиндров."),
            NumberRange(min=1, message="Число цилиндров должно быть положительным."),
        ],
    )
    horsepower = FloatField(
        "Мощность, л. с.",
        validators=[
            InputRequired(message="Введите мощность двигателя."),
            NumberRange(min=0.01, message="Мощность должна быть не меньше 0,01 л. с."),
        ],
    )
    weight_kg = FloatField(
        "Масса, кг",
        validators=[
            InputRequired(message="Введите массу автомобиля."),
            NumberRange(min=0.01, message="Масса должна быть не меньше 0,01 кг."),
        ],
    )
    model_year = IntegerField(
        "Модельный год",
        validators=[
            InputRequired(message="Введите модельный год."),
            NumberRange(min=1000, max=9999, message="Введите год четырьмя цифрами."),
        ],
    )
    submit = SubmitField("Рассчитать расход")
