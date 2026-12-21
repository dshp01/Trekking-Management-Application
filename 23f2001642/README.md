# Trek Portal

MAD-1 Project (May 2026 Term) - IITM BS Degree

Web application to manage trekking expeditions, bookings and members. Made with Flask.

## Roles
- **Admin** - creates expeditions, approves guides, blocks members, sees all bookings and stats. (default account already exists)
- **Trek Guide** - assigned to expeditions by admin, updates seats/status, confirms bookings.
- **Trekker** - signs up, joins expeditions, drops bookings, checks past treks.

## Tech used
- Python Flask (application factory + blueprints)
- Flask-Login for the login sessions
- Flask-SQLAlchemy + SQLite
- Jinja2 templates
- Bootstrap 5 + custom sidebar CSS
- Chart.js for the stats page

## Setup
```
pip install -r requirements.txt
python app.py
```
Then visit http://127.0.0.1:5000

## Default admin
- login id: `admin`
- password: `admin123`

## Project layout
```
app.py                  -> starts the app
config.py               -> app configuration
application/
    __init__.py         -> app factory + login manager + admin seeding
    database.py         -> the SQLAlchemy object
    models.py           -> Member, Expedition, Reservation tables
    helpers.py          -> only_for() role decorator
    auth.py             -> sign in / sign up / sign out
    admin_routes.py     -> admin blueprint
    guide_routes.py     -> guide blueprint
    trekker_routes.py   -> trekker blueprint
    templates/          -> html files (grouped by role)
    static/css/         -> stylesheet
```
