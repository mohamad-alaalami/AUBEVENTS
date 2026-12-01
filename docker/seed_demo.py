"""Seeds demo data so a fresh container is usable at once: two verified accounts and upcoming events.

Sign-up normally needs an emailed verification code, which a demo visitor cannot receive, so the
accounts below are created already verified. Safe to run on every start (it only adds what is missing).
"""
import os
import sys
from datetime import datetime, timedelta

import bcrypt
from sqlmodel import Session, select

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.database import create_event, create_user, get_engine, get_user, update_is_admin, update_is_verified  # noqa: E402
from database.tables import Events  # noqa: E402

PASSWORD = os.getenv("DEMO_PASSWORD", "AubEvents-demo1")
ACCOUNTS = [  # email, first name, last name, admin?
    ("student@mail.aub.edu", "Demo", "Student", False),
    ("admin@mail.aub.edu", "Demo", "Admin", True),
]
for email, first, last, admin in ACCOUNTS:
    if not get_user(email):
        create_user(email, bcrypt.hashpw(PASSWORD.encode(), bcrypt.gensalt()).decode(), first, last)
    update_is_verified(email, True)
    update_is_admin(email, admin)

# Times are UTC (Beirut is UTC+2): 08:00 UTC shows as 10:00 AM on campus.
today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
EVENTS = [
    ("Fall Career Fair", "Meet recruiters from more than 60 companies hiring AUB students and graduates.",
     7, 8, "Charles Hostler Student Center", 300, "Career"),
    ("Intro to Cloud Computing Workshop", "Hands-on session: deploy your first web app on AWS in under an hour.",
     3, 13, "Bechtel Engineering, Room 503", 40, "Workshop"),
    ("Hackathon Kickoff", "Form teams, hear the challenges and start building. Pizza included.",
     10, 15, "Van Dyck Hall", 120, "Competition"),
    ("Green Oval Movie Night", "Open-air screening on the Green Oval. Bring a blanket.",
     5, 17, "Green Oval", 200, "Social"),
    ("Research Poster Day", "Undergraduate research projects from every faculty, with judges and prizes.",
     14, 9, "College Hall", 150, "Academic"),
]
with Session(get_engine()) as session:
    existing = {e.title for e in session.exec(select(Events)).all()}
for title, description, days, hour, location, capacity, category in EVENTS:
    if title not in existing:
        create_event(title=title, description=description, date=today + timedelta(days=days, hours=hour),
                     location=location, capacity=capacity, available_seats=capacity, category=category,
                     created_by="admin@mail.aub.edu")
print("Demo data ready: log in as student@mail.aub.edu or admin@mail.aub.edu")
