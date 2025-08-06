from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Patient, Prescription, AuditEvent

rx_bp = Blueprint("rx", __name__, url_prefix="/prescriptions")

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

@rx_bp.route("/")
@login_required
def list_rx():
    items = Prescription.query.order_by(Prescription.created_at.desc()).all()
    patient_map = {p.id: f"{p.first_name} {p.last_name}" for p in Patient.query.all()}
    return render_template("prescriptions.html", prescriptions=items, patient_map=patient_map)

@rx_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_rx():
    patients = Patient.query.order_by(Patient.last_name.asc()).all()
    if request.method == "POST":
        rx = Prescription(
            patient_id=int(request.form["patient_id"]),
            medication_name=request.form["medication_name"].strip(),
            dosage=request.form.get("dosage","").strip(),
            frequency=request.form.get("frequency","").strip(),
            start_date=request.form.get("start_date","").strip(),
            end_date=request.form.get("end_date","").strip(),
            notes=request.form.get("notes","").strip(),
        )
        if not rx.medication_name:
            flash("Medication name is required.", "warning")
            return render_template("prescriptions.html", prescriptions=[], patient_map={}, patients=patients, form_mode="add")
        db.session.add(rx)
        db.session.commit()
        log_audit("create", "prescription", rx.id, f"RX for patient {rx.patient_id}")
        flash("Prescription created.", "success")
        return redirect(url_for("rx.list_rx"))
    return render_template("prescriptions.html", prescriptions=[], patient_map={}, patients=patients, form_mode="add")

@rx_bp.route("/<int:rid>/delete", methods=["POST"])
@login_required
def delete_rx(rid):
    rx = Prescription.query.get_or_404(rid)
    db.session.delete(rx)
    db.session.commit()
    log_audit("delete", "prescription", rid, "Deleted prescription")
    flash("Prescription deleted.", "success")
    return redirect(url_for("rx.list_rx"))
