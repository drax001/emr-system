from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models import db, Appointment, Patient

appts_bp = Blueprint("appts", __name__, url_prefix="/appointments")

@appts_bp.route("/")
@login_required
def list_appointments():
    items = Appointment.query.order_by(Appointment.scheduled_for.asc()).all()
    # Load simple patient map to show names
    patient_map = {p.id: f"{p.first_name} {p.last_name}" for p in Patient.query.all()}
    return render_template("appointments.html", appointments=items, patient_map=patient_map)

@appts_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_appointment():
    patients = Patient.query.order_by(Patient.last_name.asc()).all()
    if request.method == "POST":
        appt = Appointment(
            patient_id=int(request.form.get("patient_id")),
            scheduled_for=request.form.get("scheduled_for","").strip(),
            reason=request.form.get("reason","").strip(),
            notes=request.form.get("notes","").strip(),
        )
        db.session.add(appt)
        db.session.commit()
        flash("Appointment created.", "success")
        return redirect(url_for("appts.list_appointments"))
    return render_template("appointments.html", appointments=[], patient_map={}, patients=patients, form_mode="add")

@appts_bp.route("/<int:aid>/delete", methods=["POST"])
@login_required
def delete_appointment(aid):
    appt = Appointment.query.get_or_404(aid)
    db.session.delete(appt)
    db.session.commit()
    flash("Appointment deleted.", "success")
    return redirect(url_for("appts.list_appointments"))
