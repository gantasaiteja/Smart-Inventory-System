from database import db


class User(db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(db.String(20), unique=True)

    full_name = db.Column(db.String(100), nullable=False)

    username = db.Column(db.String(50), unique=True, nullable=False)

    email = db.Column(db.String(100), unique=True, nullable=False)

    phone = db.Column(db.String(20))

    department = db.Column(db.String(50))

    password = db.Column(db.String(255), nullable=False)

    status = db.Column(db.String(20), default="Pending")

    role = db.Column(db.String(20), default="Employee")