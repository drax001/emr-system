from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# ---- Users & Roles ----
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default="doctor")  # admin | doctor | nurse

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)

# ---- Patients ----
class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    dob = db.Column(db.String(10))  # simple: YYYY-MM-DD (keep basic)
    gender = db.Column(db.String(20))
    phone = db.Column(db.String(40))
    email = db.Column(db.String(120))
    address = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    appointments = db.relationship("Appointment", backref="patient", lazy=True, cascade="all, delete-orphan")

# ---- Appointments ----
class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patient.id"), nullable=False)
    scheduled_for = db.Column(db.String(16))  # "YYYY-MM-DD HH:MM"
    reason = db.Column(db.String(200))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ---- Prescriptions (M2) ----
class Prescription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patient.id"), nullable=False)
    medication_name = db.Column(db.String(160), nullable=False)
    dosage = db.Column(db.String(120))       # e.g., "500 mg"
    frequency = db.Column(db.String(120))    # e.g., "BID"
    start_date = db.Column(db.String(10))    # "YYYY-MM-DD"
    end_date = db.Column(db.String(10))      # optional
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ---- Lab Results (M3) ----
class LabResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patient.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    file_path = db.Column(db.String(300), nullable=False)  # relative path under static/uploads
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    remarks = db.Column(db.Text)

# ---- Audit Log (M4) ----
class AuditEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    actor_user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    action = db.Column(db.String(30), nullable=False)  # create|update|delete|login|logout|view
    resource_type = db.Column(db.String(40), nullable=False)  # patient|appointment|prescription|lab|auth|pdf
    resource_id = db.Column(db.String(60))  # id or slug
    details = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    actor = db.relationship("User", backref="audit_events")