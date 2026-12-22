from flask import Blueprint, render_template, request, redirect, url_for, flash

from .database import sql
from .models import Member, Expedition, Reservation
from .helpers import only_for

admin_bp = Blueprint("admin_bp", __name__, url_prefix="/admin")


@admin_bp.route("/overview")
@only_for("admin")
def overview():
    trek_count = Expedition.query.count()
    trekker_count = Member.query.filter_by(member_type="trekker").count()
    guide_count = Member.query.filter_by(member_type="guide", approval="approved").count()
    res_count = Reservation.query.count()

    waiting_guides = Member.query.filter_by(member_type="guide", approval="waiting").all()

    return render_template("admin/overview.html", trek_count=trek_count,
                           trekker_count=trekker_count, guide_count=guide_count,
                           res_count=res_count, waiting_guides=waiting_guides)


# ---- expeditions ----

@admin_bp.route("/expeditions")
@only_for("admin")
def expeditions():
    all_treks = Expedition.query.all()
    guides = Member.query.filter_by(member_type="guide", approval="approved").all()
    return render_template("admin/expeditions.html", all_treks=all_treks, guides=guides)


@admin_bp.route("/expedition/new", methods=["GET", "POST"])
@only_for("admin")
def new_expedition():
    if request.method == "POST":
        f = request.form
        try:
            num_days = int(f.get("num_days"))
            seats = int(f.get("seats"))
            cost = float(f.get("cost"))
        except (TypeError, ValueError):
            flash("Days, seats, and cost must be valid numbers.", "danger")
            return redirect(url_for("admin_bp.new_expedition"))

        if num_days < 1 or seats < 0 or cost < 0:
            flash("Days must be at least 1, and seats/cost cannot be negative.", "danger")
            return redirect(url_for("admin_bp.new_expedition"))

        trek = Expedition(
            title=(f.get("title") or "").strip(),
            place=(f.get("place") or "").strip(),
            level=f.get("level"),
            num_days=num_days,
            seats=seats,
            cost=cost,
            from_date=f.get("from_date"),
            to_date=f.get("to_date"),
            notes=f.get("notes"),
            is_open=True,
        )
        sql.session.add(trek)
        sql.session.commit()
        flash("New expedition created.", "success")
        return redirect(url_for("admin_bp.expeditions"))
    return render_template("admin/expedition_form.html", trek=None)


@admin_bp.route("/expedition/<int:tid>/edit", methods=["GET", "POST"])
@only_for("admin")
def edit_expedition(tid):
    trek = Expedition.query.get_or_404(tid)
    if request.method == "POST":
        f = request.form
        try:
            num_days = int(f.get("num_days"))
            seats = int(f.get("seats"))
            cost = float(f.get("cost"))
        except (TypeError, ValueError):
            flash("Days, seats, and cost must be valid numbers.", "danger")
            return redirect(url_for("admin_bp.edit_expedition", tid=tid))

        if num_days < 1 or seats < 0 or cost < 0:
            flash("Days must be at least 1, and seats/cost cannot be negative.", "danger")
            return redirect(url_for("admin_bp.edit_expedition", tid=tid))

        trek.title = (f.get("title") or "").strip()
        trek.place = (f.get("place") or "").strip()
        trek.level = f.get("level")
        trek.num_days = num_days
        trek.seats = seats
        trek.cost = cost
        trek.from_date = f.get("from_date")
        trek.to_date = f.get("to_date")
        trek.notes = f.get("notes")
        trek.is_open = True if f.get("is_open") == "yes" else False
        sql.session.commit()
        flash("Expedition details saved.", "success")
        return redirect(url_for("admin_bp.expeditions"))
    return render_template("admin/expedition_form.html", trek=trek)


@admin_bp.route("/expedition/<int:tid>/remove")
@only_for("admin")
def remove_expedition(tid):
    trek = Expedition.query.get_or_404(tid)
    # clear its reservations first
    Reservation.query.filter_by(trek_id=tid).delete()
    sql.session.delete(trek)
    sql.session.commit()
    flash("Expedition removed.", "info")
    return redirect(url_for("admin_bp.expeditions"))


@admin_bp.route("/expedition/<int:tid>/setguide", methods=["POST"])
@only_for("admin")
def set_guide(tid):
    trek = Expedition.query.get_or_404(tid)
    gid = request.form.get("guide_id")
    trek.guide_id = None if gid == "" else int(gid)
    sql.session.commit()
    flash("Guide updated for this expedition.", "success")
    return redirect(url_for("admin_bp.expeditions"))


# ---- guide approvals ----

@admin_bp.route("/guide/<int:mid>/approve")
@only_for("admin")
def approve_guide(mid):
    g = Member.query.get_or_404(mid)
    g.approval = "approved"
    sql.session.commit()
    flash("Guide approved.", "success")
    return redirect(url_for("admin_bp.overview"))


@admin_bp.route("/guide/<int:mid>/decline")
@only_for("admin")
def decline_guide(mid):
    g = Member.query.get_or_404(mid)
    sql.session.delete(g)
    sql.session.commit()
    flash("Guide request declined.", "info")
    return redirect(url_for("admin_bp.overview"))


# ---- members ----

@admin_bp.route("/members")
@only_for("admin")
def members():
    trekkers = Member.query.filter_by(member_type="trekker").all()
    guides = Member.query.filter_by(member_type="guide").all()
    return render_template("admin/members.html", trekkers=trekkers, guides=guides)


@admin_bp.route("/member/<int:mid>/block")
@only_for("admin")
def toggle_block(mid):
    m = Member.query.get_or_404(mid)
    if m.member_type == "admin":
        flash("Cannot block an admin account.", "danger")
        return redirect(url_for("admin_bp.members"))
    m.blocked = not m.blocked
    sql.session.commit()
    flash("Member block status changed.", "warning")
    return redirect(url_for("admin_bp.members"))


# ---- bookings + search + charts ----

@admin_bp.route("/bookings")
@only_for("admin")
def bookings():
    all_res = Reservation.query.order_by(Reservation.created_on.desc()).all()
    return render_template("admin/bookings.html", all_res=all_res)


@admin_bp.route("/find", methods=["GET", "POST"])
@only_for("admin")
def find():
    hits = []
    term = ""
    category = "expedition"
    if request.method == "POST":
        term = request.form.get("term", "")
        category = request.form.get("category")
        by_id = int(term) if term.isdigit() else None
        if category == "expedition":
            hits = Expedition.query.filter(sql.or_(Expedition.trek_id == by_id,
                                                    Expedition.title.contains(term))).all()
        elif category == "trekker":
            hits = Member.query.filter(sql.or_(Member.member_id == by_id,
                                               Member.full_name.contains(term)),
                                       Member.member_type == "trekker").all()
        else:
            hits = Member.query.filter(sql.or_(Member.member_id == by_id,
                                               Member.full_name.contains(term)),
                                       Member.member_type == "guide").all()
    return render_template("admin/find.html", hits=hits, term=term, category=category)


@admin_bp.route("/stats")
@only_for("admin")
def stats():
    # counts for the reservation state chart
    waiting = Reservation.query.filter_by(state="waiting").count()
    confirmed = Reservation.query.filter_by(state="confirmed").count()
    done = Reservation.query.filter_by(state="done").count()
    dropped = Reservation.query.filter_by(state="dropped").count()

    # counts for difficulty chart
    easy = Expedition.query.filter_by(level="Easy").count()
    moderate = Expedition.query.filter_by(level="Moderate").count()
    hard = Expedition.query.filter_by(level="Hard").count()

    return render_template("admin/stats.html", waiting=waiting, confirmed=confirmed,
                           done=done, dropped=dropped, easy=easy, moderate=moderate, hard=hard)
