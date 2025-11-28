from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Incident

user_bp = Blueprint('user', __name__, url_prefix='/user')

@user_bp.route('/dashboard')
@login_required
def user_dashboard():
    if current_user.role != 'user':
        return render_template('errors/403.html'), 403

    # Filter incidents reported by the current user
    user_incidents = Incident.query.filter_by(reporter_id=current_user.id).all()

    total_reported = len(user_incidents)
    open_incidents = sum(1 for i in user_incidents if i.status == 'Open')
    resolved = sum(1 for i in user_incidents if i.status == 'Resolved')

    recent_incidents = sorted(user_incidents, key=lambda i: i.date_reported, reverse=True)[:5]

    return render_template(
        'user/dashboard.html',
        total_reported=total_reported,
        open_incidents=open_incidents,
        resolved=resolved,
        recent_incidents=recent_incidents
    )
