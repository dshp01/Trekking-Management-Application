from flask import Flask
from flask_login import LoginManager
from werkzeug.security import generate_password_hash

from config import Config
from .database import sql
from .models import Member

# login manager handles the user session for us
login_manager = LoginManager()
login_manager.login_view = "auth.signin"


@login_manager.user_loader
def load_member(mid):
    return Member.query.get(int(mid))


def build_app():
    app = Flask(__name__, static_folder=".", static_url_path="/static")
    app.config.from_object(Config)

    sql.init_app(app)
    login_manager.init_app(app)

    # register the different route files (blueprints)
    from .auth import auth_bp
    from .admin_routes import admin_bp
    from .guide_routes import guide_bp
    from .trekker_routes import trekker_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(guide_bp)
    app.register_blueprint(trekker_bp)

    with app.app_context():
        sql.create_all()
        seed_admin()

    return app


# make the default admin account once
def seed_admin():
    boss = Member.query.filter_by(member_type="admin").first()
    if boss is None:
        boss = Member(
            login_id="admin",
            pass_hash=generate_password_hash("admin123"),
            full_name="Site Admin",
            member_type="admin",
            approval="approved",
        )
        sql.session.add(boss)
        sql.session.commit()
