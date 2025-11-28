from app import db, login_manager, bcrypt
from flask_login import UserMixin
from datetime import datetime


# ----------------- LOGIN MANAGER -----------------
@login_manager.user_loader
def load_user(user_id):
    """Flask-Login user loader."""
    return User.query.get(int(user_id))


# ----------------- USER MODEL -----------------
class User(db.Model, UserMixin):
    """Stores user account information and roles."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    # Role types: admin / staff / user
    role = db.Column(db.String(20), default='user', nullable=False)

    # Optional department (only if role == 'staff')
    department = db.Column(db.String(50), nullable=True)
    # Examples: 'ICT Staff', 'Network Staff', 'Software Staff', 'Hardware Staff'

    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    # Password helpers
    def set_password(self, password):
        """Hash and store user password."""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        """Verify password."""
        return bcrypt.check_password_hash(self.password_hash, password)

    def __repr__(self):
        dept = f" ({self.department})" if self.department else ""
        return f"<User {self.username} - {self.role}{dept}>"


# ----------------- INCIDENT MODEL -----------------
class Incident(db.Model):
    """Represents IT service incidents (tickets)."""
    __tablename__ = 'incidents'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    priority = db.Column(db.String(20), nullable=False, default='Low')
    status = db.Column(db.String(20), nullable=False, default='Open')
    date_reported = db.Column(db.DateTime, default=datetime.utcnow)

    # Foreign Keys
    reporter_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    assignee_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    # Optional department-based assignment
    assigned_department = db.Column(db.String(50), nullable=True)
    # Examples: 'ICT Staff', 'Network Staff', 'Software Staff', 'Hardware Staff'

    # Feedback and resolution info
    feedback = db.Column(db.Text, nullable=True)
    resolved_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    reporter = db.relationship('User', foreign_keys=[reporter_id], backref='reported_incidents', lazy=True)
    assignee = db.relationship('User', foreign_keys=[assignee_id], backref='assigned_incidents', lazy=True)

    def __repr__(self):
        assigned = self.assignee.username if self.assignee else (self.assigned_department or "Unassigned")
        return f"<Incident {self.title} - {self.status} - Assigned to: {assigned}>"
