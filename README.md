# EMR System (Basic → Advanced Milestones)

A portfolio-ready **Electronic Medical Record (EMR)** system built with **Flask** and **SQLite**.  
Designed for both **naturopathic and traditional clinics**, this system includes patient management, appointments, prescriptions, lab uploads, and PDF patient summaries.

---

## 🚀 Features
### **Core (Milestone 1)**
- Role-based login (Admin / Doctor / Nurse)
- Patient records (CRUD + search)
- Appointment scheduling

### **Milestones 2–5**
- **Prescriptions:** Manage medication orders per patient
- **Lab Results:** Upload PDF/images for patient records
- **Audit Log:** Track all actions (create, update, delete, login, PDF generation)
- **Patient Summary PDF:** One-click PDF report with appointments, prescriptions, labs

---

## 🛠 Tech Stack
- **Backend:** Flask, Flask-Login, Flask-SQLAlchemy
- **Database:** SQLite (easy dev setup) – upgradeable to PostgreSQL/MySQL
- **UI:** Bootstrap 5 + Jinja2 templates
- **PDF Generation:** ReportLab
- **File Uploads:** Secure handling for PDFs/Images

---

## 📂 Project Structure
emr-system/
│
├── app.py
├── config.py
├── models.py
├── requirements.txt
├── README.md
│
├── routes/
│ ├── auth_routes.py
│ ├── patient_routes.py
│ ├── appointment_routes.py
│ ├── prescription_routes.py
│ └── lab_routes.py
│
├── templates/
│ ├── base.html
│ ├── login.html
│ ├── dashboard.html
│ ├── patients.html
│ ├── patient_form.html
│ ├── appointments.html
│ ├── prescriptions.html
│ └── labs.html
│
└── static/
├── css/styles.css
└── uploads/ # uploaded lab files