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

    # how many people are booked in all my treks together
    people = 0
    for trek in my_treks:
        for r in trek.reservations:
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
    r.state = "confirmed"
    sql.session.commit()
    flash("Reservation confirmed.", "success")
    return redirect(url_for("guide_bp.reservations", tid=r.trek_id))


@guide_bp.route("/reservation/<int:rid>/finish")
@only_for("guide")
def finish(rid):
    r = Reservation.query.get_or_404(rid)
    r.state = "done"
    sql.session.commit()
    flash("Reservation marked as done.", "success")
    return redirect(url_for("guide_bp.reservations", tid=r.trek_id))
