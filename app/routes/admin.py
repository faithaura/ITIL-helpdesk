from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db, bcrypt
from app.models import User

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# ------------------ ADMIN DASHBOARD ------------------
@admin_bp.route('/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard'))
    return render_template('admin/dashboard.html', user=current_user)


# ------------------ MANAGE USERS ------------------
@admin_bp.route('/manage_users')
@login_required
def manage_users():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard'))
    users = User.query.all()
    return render_template('admin/manage_users.html', users=users)


# ------------------ ADD NEW STAFF ------------------
@admin_bp.route('/add_staff', methods=['POST'])
@login_required
def add_staff():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard'))

    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    department = request.form.get('department')

    # Check if user exists
    if User.query.filter_by(email=email).first():
        flash('A user with that email already exists.', 'warning')
        return redirect(url_for('admin.manage_users'))

    # Create new staff
    new_user = User(
        username=username,
        email=email,
        role='staff',
        department=department,
        password_hash=bcrypt.generate_password_hash(password).decode('utf-8')
    )

    db.session.add(new_user)
    db.session.commit()
    flash(f"New staff member '{username}' added successfully!", 'success')
    return redirect(url_for('admin.manage_users'))


# ------------------ DELETE USER ------------------
@admin_bp.route('/delete_user/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard'))

    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully.', 'info')
    return redirect(url_for('admin.manage_users'))


# ------------------ UPDATE ROLE ------------------
@admin_bp.route('/update_role/<int:user_id>', methods=['POST'])
@login_required
def update_user_role(user_id):
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard'))

    user = User.query.get_or_404(user_id)
    new_role = request.form.get('role')
    user.role = new_role
    db.session.commit()
    flash(f"Role updated for {user.username} to '{new_role}'.", 'success')
    return redirect(url_for('admin.manage_users'))


# ------------------ ASSIGN DEPARTMENT ------------------
@admin_bp.route('/assign_department/<int:user_id>', methods=['POST'])
@login_required
def assign_department(user_id):
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard'))

    user = User.query.get_or_404(user_id)
    department = request.form.get('department')

    if user.role == 'staff':
        user.department = department
        db.session.commit()
        flash(f"Department '{department}' assigned to {user.username}.", 'success')
    else:
        flash("Only staff can be assigned departments.", 'warning')

    return redirect(url_for('admin.manage_users'))


# ------------------ REPORTS PAGE ------------------
@admin_bp.route("/reports")
@login_required
def reports():
    from app.models import Incident

    incidents = Incident.query.order_by(Incident.date_reported.desc()).all()

    # KPI summary
    kpi = {
        "total": len(incidents),
        "open": sum(1 for i in incidents if i.status == "Open"),
        "in_progress": sum(1 for i in incidents if i.status == "In Progress"),
        "resolved": sum(1 for i in incidents if i.status == "Resolved"),
    }

    # Priority counts
    counts = {
        "low": sum(1 for i in incidents if i.priority == "Low"),
        "medium": sum(1 for i in incidents if i.priority == "Medium"),
        "high": sum(1 for i in incidents if i.priority == "High"),
    }

    return render_template(
        "admin/reports.html",
        incidents=incidents,
        kpi=kpi,
        counts=counts
    )
