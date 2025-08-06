import os
from uuid import uuid4
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, Patient, LabResult, AuditEvent

lab_bp = Blueprint("labs", __name__, url_prefix="/labs")

def log_audit(action, resource_type, resource_id=None, details=None):
    evt = AuditEvent(
        actor_user_id=current_user.id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id else None,
        details=details or ""
    )
    db.session.add(evt)
    db.session.commit()

def allowed_file(filename):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in current_app.config["ALLOWED_EXTENSIONS"]

@lab_bp.route("/")
@login_required
def list_labs():
    items = LabResult.query.order_by(LabResult.uploaded_at.desc()).all()
    patient_map = {p.id: f"{p.first_name} {p.last_name}" for p in Patient.query.all()}
    return render_template("labs.html", lab_results=items, patient_map=patient_map)

@lab_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload_lab():
    patients = Patient.query.order_by(Patient.last_name.asc()).all()
    if request.method == "POST":
        patient_id = int(request.form["patient_id"])
        title = request.form["title"].strip()
        remarks = request.form.get("remarks","").strip()
        file = request.files.get("file")

        if not title or not file or file.filename == "":
            flash("Title and file are required.", "warning")
            return render_template("labs.html", lab_results=[], patient_map={}, patients=patients, form_mode="upload")

        if not allowed_file(file.filename):
            flash("Unsupported file type. Allowed: pdf, png, jpg, jpeg", "danger")
            return render_template("labs.html", lab_results=[], patient_map={}, patients=patients, form_mode="upload")

        # Ensure uploads directory exists
        os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)

        # Unique filename
        original = secure_filename(file.filename)
        unique_name = f"{uuid4().hex}_{original}"
        save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
        file.save(save_path)

        rel_path = os.path.relpath(save_path, os.path.join(current_app.root_path, "static"))

        lab = LabResult(
            patient_id=patient_id,
            title=title,
            file_path=rel_path.replace("\\", "/"),  # windows-safe
            remarks=remarks
        )
        db.session.add(lab)
        db.session.commit()
        log_audit("create", "lab", lab.id, f"Uploaded lab for patient {patient_id}")
        flash("Lab result uploaded.", "success")
        return redirect(url_for("labs.list_labs"))

    return render_template("labs.html", lab_results=[], patient_map={}, patients=patients, form_mode="upload")

@lab_bp.route("/<int:lbid>/delete", methods=["POST"])
@login_required
def delete_lab(lbid):
    lab = LabResult.query.get_or_404(lbid)
    db.session.delete(lab)
    db.session.commit()
    log_audit("delete", "lab", lbid, "Deleted lab result")
    flash("Lab result deleted.", "success")
    return redirect(url_for("labs.list_labs"))
