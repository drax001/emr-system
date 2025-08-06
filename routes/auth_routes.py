from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, AuditEvent

auth_bp = Blueprint("auth", __name__)

def log_audit(action, details=""):
    if current_user.is_authenticated:
        actor_id = current_user.id
    else:
        # Anonymous login attempt
        actor = User.query.filter_by(username=request.form.get("username","")).first()
        actor_id = actor.id if actor else 0
    evt = AuditEvent(actor_user_id=actor_id, action=action, resource_type="auth", details=details)
    db.session.add(evt)
    db.session.commit()

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            log_audit("login", f"user={username}")
            return redirect(url_for("dashboard"))
        flash("Invalid credentials", "danger")
        log_audit("login", f"failed user={username}")
    return render_template("login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    log_audit("logout", f"user={current_user.username}")
    logout_user()
    return redirect(url_for("auth.login"))
