from datetime import datetime, timezone

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from .extensions import db
from .forms import LoginForm
from .models import AuditLog, User


auth_bp = Blueprint("auth", __name__)


def write_audit(event_type, detail=None, user=None):
    """Save a short record of important actions."""
    actor = user
    if actor is None and current_user.is_authenticated:
        actor = current_user

    user_id = actor.id if actor else None
    log = AuditLog(user_id=user_id, event_type=event_type, detail=detail)
    db.session.add(log)
    db.session.commit()


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Display the login page and check the submitted account details."""
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = LoginForm()
    locked_until = session.get("login_locked_until", 0)
    now = datetime.now(timezone.utc).timestamp()

    if locked_until and now < locked_until:
        flash("Too many attempts. Please wait five minutes before trying again.", "error")
        return render_template("login.html", form=form), 429

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email, active=True).first()

        if user and user.check_password(form.password.data):
            session.pop("login_failures", None)
            session.pop("login_locked_until", None)
            login_user(
                user,
                remember=form.remember.data,
                duration=current_app.permanent_session_lifetime,
            )
            write_audit("login_success", user=user)

            next_url = request.args.get("next")
            if next_url and next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)

            return redirect(url_for("main.dashboard"))

        failures = session.get("login_failures", 0) + 1
        session["login_failures"] = failures

        if failures >= 5:
            session["login_locked_until"] = now + 300

        write_audit("login_failed", "Invalid credentials")
        flash("Invalid email or password.", "error")

    return render_template("login.html", form=form)


@auth_bp.post("/logout")
@login_required
def logout():
    write_audit("logout")
    logout_user()
    session.clear()
    flash("You have signed out securely.", "success")
    return redirect(url_for("auth.login"))
