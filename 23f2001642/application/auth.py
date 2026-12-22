from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from .database import sql
from .models import Member

auth_bp = Blueprint("auth", __name__)


# where to send a person after they log in, based on their type
def landing_page(member):
    if member.member_type == "admin":
        return url_for("admin_bp.overview")
    elif member.member_type == "guide":
        return url_for("guide_bp.home")
    else:
        return url_for("trekker_bp.explore")


@auth_bp.route("/")
def start():
    if current_user.is_authenticated:
        return redirect(landing_page(current_user))
    return render_template("welcome.html")


@auth_bp.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        lid = (request.form.get("login_id") or "").strip()
        pw = request.form.get("password") or ""
        person = Member.query.filter_by(login_id=lid).first()

        if person is None or not check_password_hash(person.pass_hash, pw):
            flash("Invalid login id or password.", "danger")
            return redirect(url_for("auth.signin"))

        if person.blocked:
            flash("Your account has been blocked by admin.", "danger")
            return redirect(url_for("auth.signin"))

        # guides can only enter after admin approves them
        if person.member_type == "guide" and person.approval != "approved":
            flash("Guide account still waiting for admin approval.", "warning")
            return redirect(url_for("auth.signin"))

        login_user(person)
        return redirect(landing_page(person))

    return render_template("signin.html")


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        lid = (request.form.get("login_id") or "").strip()
        pw = request.form.get("password") or ""
        fname = (request.form.get("full_name") or "").strip()
        ph = (request.form.get("phone") or "").strip()
        mtype = request.form.get("member_type")

        if not lid or not pw or not fname:
            flash("Login ID, password, and full name are required.", "danger")
            return redirect(url_for("auth.signup"))

        if mtype not in ("trekker", "guide"):
            mtype = "trekker"

        # do not allow duplicate login id
        if Member.query.filter_by(login_id=lid).first():
            flash("That login id is already taken.", "danger")
            return redirect(url_for("auth.signup"))

        # guides need approval, trekkers are approved directly
        appr = "waiting" if mtype == "guide" else "approved"

        person = Member(
            login_id=lid,
            pass_hash=generate_password_hash(pw),
            full_name=fname,
            phone=ph,
            member_type=mtype,
            approval=appr,
        )
        sql.session.add(person)
        sql.session.commit()

        if mtype == "guide":
            flash("Signup done. Admin will approve your guide account soon.", "info")
        else:
            flash("Signup done. You can sign in now.", "success")
        return redirect(url_for("auth.signin"))

    return render_template("signup.html")


@auth_bp.route("/signout")
def signout():
    logout_user()
    flash("You have signed out.", "info")
    return redirect(url_for("auth.start"))
