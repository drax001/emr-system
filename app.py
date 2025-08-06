import os
from flask import Flask, render_template
from flask_login import LoginManager, login_required, current_user
from config import Config
from models import db, User
from routes.auth_routes import auth_bp
from routes.patient_routes import patients_bp
from routes.appointment_routes import appts_bp
from routes.prescription_routes import rx_bp
from routes.lab_routes import lab_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure instance and uploads directories exist
    os.makedirs(os.path.join(os.path.dirname(__file__), "instance"), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)

    # Setup login
    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(appts_bp)
    app.register_blueprint(rx_bp)
    app.register_blueprint(lab_bp)

    @app.route("/")
    @login_required
    def dashboard():
        return render_template("dashboard.html", user=current_user)

    # CLI: init database and create an admin if none exists
    @app.cli.command("init-db")
    def init_db():
        with app.app_context():
            db.create_all()
            if not User.query.filter_by(username="admin").first():
                admin = User(username="admin", role="admin")
                admin.set_password("admin123")
                db.session.add(admin)
                db.session.commit()
                print("Created admin user: admin / admin123")
            else:
                print("Admin already exists.")
            print("DB ready.")

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
