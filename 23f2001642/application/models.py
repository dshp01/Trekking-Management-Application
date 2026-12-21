from datetime import datetime
from flask_login import UserMixin
from .database import sql


# every person who logs in is a Member
# member_type decides what they can do: admin / guide / trekker
class Member(UserMixin, sql.Model):
    __tablename__ = "members"
    member_id = sql.Column(sql.Integer, primary_key=True)
    login_id = sql.Column(sql.String(60), unique=True, nullable=False)
    pass_hash = sql.Column(sql.String(256), nullable=False)
    full_name = sql.Column(sql.String(120))
    phone = sql.Column(sql.String(40))
    member_type = sql.Column(sql.String(15), default="trekker")
    approval = sql.Column(sql.String(15), default="approved")   # guides start as 'waiting'
    blocked = sql.Column(sql.Boolean, default=False)
    created_on = sql.Column(sql.DateTime, default=datetime.now)

    guided_treks = sql.relationship("Expedition", backref="guide", lazy=True)
    my_reservations = sql.relationship("Reservation", backref="member", lazy=True)

    # flask-login uses this to get the id
    def get_id(self):
        return str(self.member_id)


# an Expedition is one trek that people can join
class Expedition(sql.Model):
    __tablename__ = "expeditions"
    trek_id = sql.Column(sql.Integer, primary_key=True)
    title = sql.Column(sql.String(120), nullable=False)
    place = sql.Column(sql.String(120))
    level = sql.Column(sql.String(20))          # Easy / Moderate / Hard
    num_days = sql.Column(sql.Integer)
    seats = sql.Column(sql.Integer, default=0)  # seats still open
    cost = sql.Column(sql.Float, default=0)
    from_date = sql.Column(sql.String(30))
    to_date = sql.Column(sql.String(30))
    notes = sql.Column(sql.Text)                # small description
    is_open = sql.Column(sql.Boolean, default=True)
    progress = sql.Column(sql.String(15), default="upcoming")  # upcoming / started / completed
    guide_id = sql.Column(sql.Integer, sql.ForeignKey("members.member_id"))

    reservations = sql.relationship("Reservation", backref="trek", lazy=True)


# a Reservation is a trekker booking an expedition
class Reservation(sql.Model):
    __tablename__ = "reservations"
    res_id = sql.Column(sql.Integer, primary_key=True)
    member_id = sql.Column(sql.Integer, sql.ForeignKey("members.member_id"))
    trek_id = sql.Column(sql.Integer, sql.ForeignKey("expeditions.trek_id"))
    head_count = sql.Column(sql.Integer, default=1)
    from_date = sql.Column(sql.String(30))
    to_date = sql.Column(sql.String(30))
    # possible states: waiting / confirmed / done / dropped
    state = sql.Column(sql.String(15), default="waiting")
    created_on = sql.Column(sql.DateTime, default=datetime.now)
