from io import BytesIO
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from models import db, Patient, Prescription, Appointment, LabResult, AuditEvent

patients_bp = Blueprint("patients", __name__, url_prefix="/patients")

def log_audit(action, resource_id=None, details=None):
    evt = AuditEvent(
        actor_user_id=current_user.id,
        action=action,
        resource_type="patient",
        resource_id=str(resource_id) if resource_id else None,
        details=details or ""
    )
    db.session.add(evt)
    db.session.commit()

@patients_bp.route("/")
@login_required
def list_patients():
    q = request.args.get("q", "").strip()
    if q:
        items = Patient.query.filter(
            (Patient.first_name.ilike(f"%{q}%")) | (Patient.last_name.ilike(f"%{q}%"))
        ).order_by(Patient.last_name.asc()).all()
    else:
        items = Patient.query.order_by(Patient.last_name.asc()).all()
    return render_template("patients.html", patients=items, q=q)

@patients_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_patient():
    if request.method == "POST":
        p = Patient(
            first_name=request.form.get("first_name","").strip(),
            last_name=request.form.get("last_name","").strip(),
            dob=request.form.get("dob","").strip(),
            gender=request.form.get("gender","").strip(),
            phone=request.form.get("phone","").strip(),
            email=request.form.get("email","").strip(),
            address=request.form.get("address","").strip(),
        )
        if not p.first_name or not p.last_name:
            flash("First and last name are required.", "warning")
            return render_template("patient_form.html", patient=p)
        db.session.add(p)
        db.session.commit()
        log_audit("create", p.id, f"Created patient {p.last_name}, {p.first_name}")
        flash("Patient created.", "success")
        return redirect(url_for("patients.list_patients"))
    return render_template("patient_form.html", patient=None)

@patients_bp.route("/<int:pid>/edit", methods=["GET", "POST"])
@login_required
def edit_patient(pid):
    p = Patient.query.get_or_404(pid)
    if request.method == "POST":
        p.first_name = request.form.get("first_name","").strip()
        p.last_name = request.form.get("last_name","").strip()
        p.dob = request.form.get("dob","").strip()
        p.gender = request.form.get("gender","").strip()
        p.phone = request.form.get("phone","").strip()
        p.email = request.form.get("email","").strip()
        p.address = request.form.get("address","").strip()
        db.session.commit()
        log_audit("update", p.id, "Updated patient")
        flash("Patient updated.", "success")
        return redirect(url_for("patients.list_patients"))
    return render_template("patient_form.html", patient=p)

@patients_bp.route("/<int:pid>/delete", methods=["POST"])
@login_required
def delete_patient(pid):
    p = Patient.query.get_or_404(pid)
    db.session.delete(p)
    db.session.commit()
    log_audit("delete", pid, "Deleted patient")
    flash("Patient deleted.", "success")
    return redirect(url_for("patients.list_patients"))

# ---- Patient Summary PDF (M5)
@patients_bp.route("/<int:pid>/summary.pdf")
@login_required
def patient_summary_pdf(pid):
    p = Patient.query.get_or_404(pid)
    appts = Appointment.query.filter_by(patient_id=pid).order_by(Appointment.scheduled_for.desc()).all()
    rxs = Prescription.query.filter_by(patient_id=pid).order_by(Prescription.created_at.desc()).all()
    labs = LabResult.query.filter_by(patient_id=pid).order_by(LabResult.uploaded_at.desc()).all()

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 40

    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, f"Patient Summary: {p.last_name}, {p.first_name}")
    y -= 20
    c.setFont("Helvetica", 10)
    c.drawString(40, y, f"DOB: {p.dob or '-'}   Gender: {p.gender or '-'}   Phone: {p.phone or '-'}")
    y -= 14
    c.drawString(40, y, f"Email: {p.email or '-'}   Address: {p.address or '-'}")
    y -= 24

    def section(title):
        nonlocal y
        if y < 100:
            c.showPage()
            y = height - 40
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, title)
        y -= 16
        c.setFont("Helvetica", 10)

    # Appointments
    section("Appointments")
    if appts:
        for a in appts[:15]:
            c.drawString(50, y, f"- {a.scheduled_for} | {a.reason or '-'}")
            y -= 12
            if y < 60:
                c.showPage(); y = height - 40
    else:
        c.drawString(50, y, "None"); y -= 12

    # Prescriptions
    section("Prescriptions")
    if rxs:
        for r in rxs[:15]:
            line = f"- {r.medication_name} {r.dosage or ''} {r.frequency or ''} ({r.start_date or ''} - {r.end_date or ''})"
            c.drawString(50, y, line.strip())
            y -= 12
            if y < 60:
                c.showPage(); y = height - 40
    else:
        c.drawString(50, y, "None"); y -= 12

    # Labs
    section("Lab Results")
    if labs:
        for l in labs[:15]:
            c.drawString(50, y, f"- {l.uploaded_at.strftime('%Y-%m-%d')} | {l.title}")
            y -= 12
            if y < 60:
                c.showPage(); y = height - 40
    else:
        c.drawString(50, y, "None"); y -= 12

    c.showPage()
    c.save()
    buffer.seek(0)

    # Audit
    log_audit("view", str(pid), "Generated patient summary PDF")

    filename = f"patient_{pid}_summary.pdf"
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype="application/pdf")
