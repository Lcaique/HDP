from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from .auth import write_audit
from .forms import AssessmentForm
from .models import AuditLog, User
from .prediction import artifacts_ready, load_evaluation, predict_record


main_bp = Blueprint("main", __name__)


# Example values shown when the assessment form first opens.
SAMPLE_VALUES = {
    "model_name": "selected",
    "age": 54,
    "sex": "M",
    "chest_pain": "ASY",
    "resting_bp": 140,
    "cholesterol": 237,
    "fasting_bs": "0",
    "resting_ecg": "Normal",
    "max_hr": 130,
    "exercise_angina": "Y",
    "oldpeak": 1.5,
    "st_slope": "Flat",
}


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", evaluation=load_evaluation(), artifacts_ready=artifacts_ready())


@main_bp.route("/assessment", methods=["GET", "POST"])
@login_required
def assessment():
    if not artifacts_ready():
        flash("Model artifacts are not available. Train the models before running an assessment.", "error")
        return redirect(url_for("main.dashboard"))

    if request.method == "GET":
        form = AssessmentForm(data=SAMPLE_VALUES)
    else:
        form = AssessmentForm()

    if form.validate_on_submit():
        record = form.as_model_record()

        try:
            result = predict_record(record, form.model_name.data)
        except (RuntimeError, ValueError) as exc:
            current_app.logger.exception("Prediction failed")
            flash(str(exc), "error")
            return render_template("assessment.html", form=form), 400
        contributions = []
        for item in result["explanations"]:
            contributions.append(abs(item["contribution"]))

        max_abs = max(contributions) if contributions else 0.01

        for item in result["explanations"]:
            width = abs(item["contribution"]) / max_abs * 100
            item["bar_width"] = round(max(12, width), 1)

        write_audit("prediction_generated", f"Model={result['model_name']}")
        return render_template("result.html", result=result, record=record)

    return render_template("assessment.html", form=form)


@main_bp.route("/models")
@login_required
def models():
    evaluation = load_evaluation()
    if evaluation is None:
        abort(503)
    return render_template("models.html", evaluation=evaluation)


@main_bp.route("/project")
@login_required
def project():
    return render_template("project.html")


@main_bp.route("/admin")
@login_required
def admin():
    if current_user.role != "admin":
        abort(403)

    logs = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(100).all()
    users = User.query.order_by(User.email).all()
    return render_template("admin.html", logs=logs, users=users)
