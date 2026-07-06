from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Violation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_no = db.Column(db.String(20), nullable=False)
    violation_type = db.Column(db.String(100))
    location = db.Column(db.String(100))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    fine = db.Column(db.Integer)
    status = db.Column(db.String(10), default="Unpaid")
    qr_code = db.Column(db.String(200))