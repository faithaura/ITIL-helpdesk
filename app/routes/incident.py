from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Incident, User
from app.forms.incident_forms import IncidentForm
from datetime import datetime

incident_bp = Blueprint('incident', __name__, url_prefix='/incidents')

@incident_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_incident():
    form = IncidentForm()
    if form.validate_on_submit():
        incident = Incident(
            title=form.title.data,
            description=form.description.data,
            category=form.category.data,
            priority=form.priority.data,
            reporter_id=current_user.id
        )
        db.session.add(incident)
        db.session.commit()
        flash('Incident created successfully!', 'success')
        return redirect(url_for('incident.list_incidents'))
    return render_template('incidents/create_incident.html', form=form)

@incident_bp.route('/list')
@login_required
def list_incidents():
    # --- Admin sees all incidents ---
    if current_user.role == 'admin':
        incidents = Incident.query.order_by(Incident.date_reported.desc()).all()

    # --- Staff sees only assigned incidents ---
    elif current_user.role == 'staff':
        incidents = (
            Incident.query.filter_by(assignee_id=current_user.id)
            .order_by(Incident.date_reported.desc())
            .all()
        )

    # --- Normal user sees only what they reported ---
    else:
        incidents = (
            Incident.query.filter_by(reporter_id=current_user.id)
            .order_by(Incident.date_reported.desc())
            .all()
        )

    return render_template('incidents/list_incidents.html', incidents=incidents)
@incident_bp.route('/assign/<int:incident_id>', methods=['GET', 'POST'])
@login_required
def assign_incident(incident_id):
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard'))

    incident = Incident.query.get_or_404(incident_id)

    # ✅ Only get users who are staff
    staff_users = User.query.filter_by(role='staff').all()

    if request.method == 'POST':
        assignee_id = request.form.get('assignee')
        if assignee_id:
            incident.assignee_id = int(assignee_id)
            db.session.commit()
            flash('Incident successfully assigned to staff.', 'success')
            return redirect(url_for('incident.list_incidents'))

    return render_template('incidents/assign_incident.html', incident=incident, users=staff_users)
@incident_bp.route('/incident/<int:incident_id>/feedback', methods=['GET', 'POST'])
@login_required
def give_feedback(incident_id):
    incident = Incident.query.get_or_404(incident_id)

    # Only staff/admin can give feedback
    if current_user.role not in ['admin', 'staff']:
        flash("Access denied.", "danger")
        return redirect(url_for('incident.list_incidents'))

    if request.method == 'POST':
        feedback_text = request.form.get('feedback')
        status = request.form.get('status')
        incident.feedback = feedback_text
        incident.status = status
        incident.resolved_at = datetime.utcnow()
        db.session.commit()

        flash(f"Feedback submitted for incident #{incident.id}.", "success")
        return redirect(url_for('incident.list_incidents'))

    return render_template('incidents/give_feedback.html', incident=incident)