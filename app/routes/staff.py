from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Incident

staff_bp = Blueprint('staff', __name__, url_prefix='/staff')

@staff_bp.route('/dashboard')
@login_required
def staff_dashboard():
    if current_user.role != 'staff':
        return render_template('errors/403.html'), 403

    assigned_incidents = Incident.query.filter_by(assignee_id=current_user.id).all()

    total_assigned = len(assigned_incidents)
    open_incidents = sum(1 for i in assigned_incidents if i.status == 'Open')
    in_progress = sum(1 for i in assigned_incidents if i.status == 'In Progress')
    resolved = sum(1 for i in assigned_incidents if i.status == 'Resolved')

    recent_incidents = sorted(assigned_incidents, key=lambda i: i.date_reported, reverse=True)[:5]

    return render_template(
        'staff/dashboard.html',
        total_assigned=total_assigned,
        open_incidents=open_incidents,
        in_progress=in_progress,
        resolved=resolved,
        recent_incidents=recent_incidents
    )
