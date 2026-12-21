import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = "trekportal-secret-2026"
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(basedir, "trekportal.sqlite3")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
