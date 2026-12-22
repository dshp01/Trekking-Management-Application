from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user

from .database import sql
from .models import Expedition, Reservation
from .helpers import only_for

guide_bp = Blueprint("guide_bp", __name__, url_prefix="/guide")


@guide_bp.route("/home")
@only_for("guide")
def home():
    my_treks = Expedition.query.filter_by(guide_id=current_user.member_id).all()

    # how many people are booked in all my treks together (excluding dropped)
    people = 0
    for trek in my_treks:
        for r in trek.reservations:
            if r.state != "dropped":
                people += r.head_count

    return render_template("guide/home.html", my_treks=my_treks, people=people)


@guide_bp.route("/expedition/<int:tid>/manage", methods=["GET", "POST"])
@only_for("guide")
def manage(tid):
    trek = Expedition.query.get_or_404(tid)
    if trek.guide_id != current_user.member_id:
        flash("This expedition is not assigned to you.", "danger")
        return redirect(url_for("guide_bp.home"))

    if request.method == "POST":
        trek.seats = request.form.get("seats")
        trek.is_open = True if request.form.get("is_open") == "yes" else False
        trek.progress = request.form.get("progress")
        sql.session.commit()
        flash("Seats and status updated.", "success")
        return redirect(url_for("guide_bp.home"))

    return render_template("guide/manage.html", trek=trek)


@guide_bp.route("/expedition/<int:tid>/reservations")
@only_for("guide")
def reservations(tid):
    trek = Expedition.query.get_or_404(tid)
    if trek.guide_id != current_user.member_id:
        flash("This expedition is not assigned to you.", "danger")
        return redirect(url_for("guide_bp.home"))
    res_list = Reservation.query.filter_by(trek_id=tid).all()
    return render_template("guide/reservations.html", trek=trek, res_list=res_list)


@guide_bp.route("/reservation/<int:rid>/confirm")
@only_for("guide")
def confirm(rid):
    r = Reservation.query.get_or_404(rid)
    if r.trek.guide_id != current_user.member_id:
        flash("This expedition is not assigned to you.", "danger")
        return redirect(url_for("guide_bp.home"))
    if r.state != "waiting":
        flash("Only waiting reservations can be confirmed.", "warning")
        return redirect(url_for("guide_bp.reservations", tid=r.trek_id))
    r.state = "confirmed"
    sql.session.commit()
    flash("Reservation confirmed.", "success")
    return redirect(url_for("guide_bp.reservations", tid=r.trek_id))


@guide_bp.route("/reservation/<int:rid>/finish")
@only_for("guide")
def finish(rid):
    r = Reservation.query.get_or_404(rid)
    if r.trek.guide_id != current_user.member_id:
        flash("This expedition is not assigned to you.", "danger")
        return redirect(url_for("guide_bp.home"))
    if r.state != "confirmed":
        flash("Only confirmed reservations can be marked as done.", "warning")
        return redirect(url_for("guide_bp.reservations", tid=r.trek_id))
    r.state = "done"
    sql.session.commit()
    flash("Reservation marked as done.", "success")
    return redirect(url_for("guide_bp.reservations", tid=r.trek_id))


@guide_bp.route("/profile", methods=["GET", "POST"])
@only_for("guide")
def profile():
    if request.method == "POST":
        fname = (request.form.get("full_name") or "").strip()
        if not fname:
            flash("Full name cannot be empty.", "danger")
            return redirect(url_for("guide_bp.profile"))
        current_user.full_name = fname
        current_user.phone = (request.form.get("phone") or "").strip()
        sql.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("guide_bp.profile"))
    return render_template("guide/profile.html")
