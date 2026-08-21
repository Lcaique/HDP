from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    FloatField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import DataRequired, Email, InputRequired, Length, NumberRange


class LoginForm(FlaskForm):
    email = StringField(
        "Email address",
        validators=[DataRequired(), Email(), Length(max=160)],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=8, max=128)],
    )
    remember = BooleanField("Remember me")
    submit = SubmitField("Sign in")


class AssessmentForm(FlaskForm):
    model_name = SelectField(
        "Prediction model",
        choices=[
            ("selected", "Selected model (recommended)"),
            ("Logistic Regression", "Logistic Regression"),
            ("Random Forest", "Random Forest"),
            ("SVM", "Support Vector Machine"),
            ("KNN", "K-Nearest Neighbours"),
        ],
        validators=[DataRequired()],
    )
    age = IntegerField(
        "Age",
        validators=[InputRequired(), NumberRange(min=18, max=100)],
    )
    sex = SelectField(
        "Sex",
        choices=[("F", "Female"), ("M", "Male")],
        validators=[DataRequired()],
    )
    chest_pain = SelectField(
        "Chest pain type",
        choices=[
            ("ASY", "Asymptomatic"),
            ("ATA", "Atypical angina"),
            ("NAP", "Non-anginal pain"),
            ("TA", "Typical angina"),
        ],
        validators=[DataRequired()],
    )
    resting_bp = IntegerField(
        "Resting blood pressure",
        validators=[InputRequired(), NumberRange(min=60, max=240)],
    )
    cholesterol = IntegerField(
        "Cholesterol",
        validators=[InputRequired(), NumberRange(min=50, max=700)],
    )
    fasting_bs = SelectField(
        "Fasting blood sugar >120 mg/dL",
        choices=[("0", "No"), ("1", "Yes")],
        validators=[DataRequired()],
    )
    resting_ecg = SelectField(
        "Resting ECG",
        choices=[
            ("Normal", "Normal"),
            ("ST", "ST-T abnormality"),
            ("LVH", "Left ventricular hypertrophy"),
        ],
        validators=[DataRequired()],
    )
    max_hr = IntegerField(
        "Maximum heart rate",
        validators=[InputRequired(), NumberRange(min=50, max=230)],
    )
    exercise_angina = SelectField(
        "Exercise-induced angina",
        choices=[("N", "No"), ("Y", "Yes")],
        validators=[DataRequired()],
    )
    oldpeak = FloatField(
        "ST depression (Oldpeak)",
        validators=[InputRequired(), NumberRange(min=-3, max=7)],
    )
    st_slope = SelectField(
        "Peak exercise ST slope",
        choices=[
            ("Up", "Upsloping"),
            ("Flat", "Flat"),
            ("Down", "Downsloping"),
        ],
        validators=[DataRequired()],
    )
    submit = SubmitField("Generate model result")

    def as_model_record(self):
        """Convert the form fields to the names used by the dataset."""
        return {
            "Age": self.age.data,
            "Sex": self.sex.data,
            "ChestPainType": self.chest_pain.data,
            "RestingBP": self.resting_bp.data,
            "Cholesterol": self.cholesterol.data,
            "FastingBS": int(self.fasting_bs.data),
            "RestingECG": self.resting_ecg.data,
            "MaxHR": self.max_hr.data,
            "ExerciseAngina": self.exercise_angina.data,
            "Oldpeak": self.oldpeak.data,
            "ST_Slope": self.st_slope.data,
        }
