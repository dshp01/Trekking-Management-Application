from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user

from .database import sql
from .models import Expedition, Reservation
from .helpers import only_for

trekker_bp = Blueprint("trekker_bp", __name__, url_prefix="/trekker")


@trekker_bp.route("/explore")
@only_for("trekker")
def explore():
    open_treks = Expedition.query.filter_by(is_open=True).all()
    return render_template("trekker/explore.html", open_treks=open_treks)


@trekker_bp.route("/join/<int:tid>", methods=["GET", "POST"])
@only_for("trekker")
def join(tid):
    trek = Expedition.query.get_or_404(tid)

    if request.method == "POST":
        try:
            count = int(request.form.get("head_count"))
        except (TypeError, ValueError):
            count = 1

        if not trek.is_open or trek.progress == "completed":
            flash("This expedition is closed for joining.", "danger")
            return redirect(url_for("trekker_bp.explore"))

        existing = Reservation.query.filter(
            Reservation.member_id == current_user.member_id,
            Reservation.trek_id == tid,
            Reservation.state.in_(["waiting", "confirmed"])
        ).first()
        if existing:
            flash("You already have an active reservation for this expedition.", "warning")
            return redirect(url_for("trekker_bp.my_trips"))

        if count < 1:
            flash("Head count must be at least 1.", "danger")
            return redirect(url_for("trekker_bp.join", tid=tid))

        if trek.seats < count:
            flash("Not enough seats left for that many people.", "danger")
            return redirect(url_for("trekker_bp.join", tid=tid))

        booking = Reservation(
            member_id=current_user.member_id,
            trek_id=tid,
            head_count=count,
            from_date=trek.from_date,
            to_date=trek.to_date,
            state="waiting",
        )
        trek.seats = trek.seats - count
        sql.session.add(booking)
        sql.session.commit()
        flash("You joined the expedition. Waiting for guide to confirm.", "success")
        return redirect(url_for("trekker_bp.my_trips"))

    return render_template("trekker/join.html", trek=trek)


@trekker_bp.route("/mytrips")
@only_for("trekker")
def my_trips():
    trips = Reservation.query.filter_by(member_id=current_user.member_id).all()
    return render_template("trekker/my_trips.html", trips=trips)


@trekker_bp.route("/drop/<int:rid>")
@only_for("trekker")
def drop(rid):
    r = Reservation.query.get_or_404(rid)
    if r.member_id != current_user.member_id:
        flash("That reservation is not yours.", "danger")
        return redirect(url_for("trekker_bp.my_trips"))
    if r.state == "done":
        flash("You cannot drop a finished trek.", "warning")
        return redirect(url_for("trekker_bp.my_trips"))
    if r.state == "dropped":
        flash("This reservation is already dropped.", "info")
        return redirect(url_for("trekker_bp.my_trips"))

    # put the seats back
    trek = Expedition.query.get(r.trek_id)
    trek.seats = trek.seats + r.head_count
    r.state = "dropped"
    sql.session.commit()
    flash("Reservation dropped.", "info")
    return redirect(url_for("trekker_bp.my_trips"))


@trekker_bp.route("/search", methods=["GET", "POST"])
@only_for("trekker")
def search():
    found = []
    term = ""
    field = "place"
    if request.method == "POST":
        term = (request.form.get("term") or "").strip()
        field = request.form.get("field")
        if field == "place":
            found = Expedition.query.filter(Expedition.place.ilike(f"%{term}%"),
                                            Expedition.is_open == True).all()
        elif field == "title":
            found = Expedition.query.filter(Expedition.title.ilike(f"%{term}%"),
                                            Expedition.is_open == True).all()
        else:
            found = Expedition.query.filter(Expedition.level.ilike(f"%{term}%"),
                                            Expedition.is_open == True).all()
    return render_template("trekker/search.html", found=found, term=term, field=field)


@trekker_bp.route("/past")
@only_for("trekker")
def past():
    # finished trips make up the history
    trips = Reservation.query.filter_by(member_id=current_user.member_id, state="done").all()
    return render_template("trekker/past.html", trips=trips)


@trekker_bp.route("/profile", methods=["GET", "POST"])
@only_for("trekker")
def profile():
    if request.method == "POST":
        fname = (request.form.get("full_name") or "").strip()
        if not fname:
            flash("Full name cannot be empty.", "danger")
            return redirect(url_for("trekker_bp.profile"))
        current_user.full_name = fname
        current_user.phone = (request.form.get("phone") or "").strip()
        sql.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("trekker_bp.profile"))
    return render_template("trekker/profile.html")
