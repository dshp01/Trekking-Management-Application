from functools import wraps
from flask import redirect, url_for, flash
from flask_login import current_user


# small decorator so i don't repeat the role check in every route
def only_for(role):
    def wrapper(fn):
        @wraps(fn)
        def inner(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for("auth.signin"))
            if current_user.member_type != role:
                flash("You are not allowed to open that page.", "danger")
                return redirect(url_for("auth.start"))
            return fn(*args, **kwargs)
        return inner
    return wrapper
