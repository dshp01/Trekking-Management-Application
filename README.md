# Trekking-Management-Application-
A trekking management application to organize treks, track routes and schedules, and manage participant bookings efficiently.

Description 
Project Title: Trekking Management Application 
Adventure groups that organise treks often manage everything approvals, bookings, seat counts by hand using 
spreadsheets or phone calls. This makes it easy to overbook a trek or lose track of who is going where. This project is a 
Flask web app that gives each type of user (Admin, Trek Staff, and Trekker) their own dashboard so treks can be 
created, approved, staffed, booked, and tracked in one place, with the system itself stopping actions like overbooking or 
letting the wrong staff member edit a trek. 
4. Technologies Used 
Technology / Library 
Purpose 
Flask 
Flask-SQLAlchemy 
Core backend web framework, routes organised as Blueprints 
ORM used to define and query the SQLite tables 
Flask-Login 
Werkzeug 
Handles login sessions and restricts pages by role 
Password hashing (generate_password_hash / 
check_password_hash) 
Jinja2 
Bootstrap 5 
Server-side templates for all pages 
Page layout and styling (loaded from CDN) 
Chart.js 
Small bar charts on the admin Stats page (bonus, not a core 
requirement) 
SQLite 
Local database file, created automatically the first time the app 
runs 
No other database or CSS framework is used, and JavaScript is not used for any required functionality it only appears 
for the optional Stats charts, Bootstrap's own navbar behaviour, and a couple of "are you sure?" confirm() pop-ups on 
delete/drop buttons. 
 
 
5. Database Schema Design / ER Diagram 
The database has three tables: 
Member (table: members) 
Column Type Notes 
member_id Integer, PK Auto-increment id 
login_id String(60) Unique, used to sign in 
pass_hash String(256) Hashed password, never stored in plain 
text 
full_name String(120)  
Phone String(40) Optional 
member_type String(15) 'admin' / 'guide' / 'trekker' 
Approval String(15) 'waiting' / 'approved' — only matters for 
guides 
Blocked Boolean Set by admin to blacklist a member 
created_on DateTime Defaults to signup time 
 
Expedition (table: expeditions) 
Column Type Notes 
trek_id Integer, PK  
Title String(120) Required 
Place String(120)  
Level String(20) 'Easy' / 'Moderate' / 'Hard' 
num_days Integer  
Seats Integer Seats still available; reduced on every 
booking 
Cost Float  
from_date / to_date String(30)  
Notes Text Short description 
is_open Boolean Whether trekkers can currently book it 
Progress String(15) 'upcoming' / 'started' / 'completed' — set 
by trek staff 
guide_id Integer, FK -> members.member_id The staff member assigned to this trek 
 
Reservation (table: reservations) 
Column Type Notes 
res_id Integer, PK  
member_id Integer, FK -> members.member_id Who booked 
trek_id Integer, FK -> expeditions.trek_id Which trek 
head_count Integer Number of seats this booking takes 
from_date / to_date String(30) Copied from the trek at booking time 
State String(15) 'waiting' / 'confirmed' / 'done' / 'dropped' 
created_on DateTime  
 
Relationships: 
• One Member (guide) :-Many Expeditions (a staff member can be assigned to several treks) 
• One Member (trekker) :- Many Reservations (a trekker can book several treks) 
• One Expedition :- Many Reservations (a trek can have several trekkers booked on it) 
The tables were kept close to the minimum needed: instead of a separate 'status' table for every possible state, plain 
string columns (member_type, approval, state, progress) are used since the list of values is small and fixed. 
Reservations are never deleted, even when dropped or completed, that is what makes the booking-history and admin
history features possible. 
6. API Resource Endpoints 
No separate JSON/REST API was built for this submission the problem statement lists API resources under 
"Recommended and/or Optional Functionalities", not the core requirements, so all functionality is served directly 
through Flask routes that render HTML templates. There is therefore no YAML API definition file in this submission. 
7. Architecture and Features 
Folder layout: 
• app.py :- creates the app and starts the dev server 
• config.py :- secret key and database URI 
• application/__init__.py :- app factory: registers blueprints, creates tables, seeds the admin account 
• application/database.py :- the single SQLAlchemy object used everywhere 
• application/models.py :- Member, Expedition, Reservation 
• application/helpers.py :- only_for(role) decorator that guards routes by member_type 
• application/auth.py :- sign in / sign up / sign out 
• application/admin_routes :- .py, guide_routes.py, trekker_routes.py — one Blueprint per role 
• application/templates/ :- Jinja2 templates, grouped in admin/, guide/, trekker/ subfolders 
• application/static/css/ :- the one stylesheet on top of Bootstrap 
Default (core) features implemented 
• Role-based login/signup, with the admin account pre-seeded and not open to public signup 
• Guides need admin approval before they can log in 
• Admin: dashboard totals, create/edit/remove treks, approve/reject guides, assign a guide to a trek, view all 
bookings, search treks/trekkers/guides by name or ID, block/unblock trekkers and guides 
• Trek staff: dashboard of assigned treks with per-trek booking counts, update seats and open/closed status, mark a 
trek as upcoming/started/completed, view and confirm/finish bookings on their treks 
• Trekker: browse open treks, search by place or difficulty, book a trek (blocked if it is closed or if there are not 
enough seats left), view booking status, view past (completed) trips, edit their own profile 
• Overbooking is prevented at the database level, a booking is rejected if it would take seats below zero 
• A trek can only be managed by the staff member it is actually assigned to (checked on every guide route) 
Additional / bonus features 
• A Stats page for the admin with two small bar charts (booking status counts, trek difficulty counts) built with 
Chart.js 
• Flash messages for every action (success/error/info banners) so the user always gets feedback 
