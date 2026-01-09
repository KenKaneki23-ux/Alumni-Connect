from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user
from app.decorators import admin_required
from app.models import User, Student, Alumni, Admin
from datetime import datetime

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    total_users = User.objects.count()
    pending_verifications = Alumni.objects(is_verified=False).count()
    verified_alumni = Alumni.objects(is_verified=True).count()
    total_students = Student.objects.count()
    
    pending_alumni = Alumni.objects(is_verified=False).order_by('-created_at').limit(10)
    
    all_users = User.objects.order_by('-created_at').limit(10)
    
    return render_template(
        'admin/dashboard.html',
        total_users=total_users,
        pending_verifications=pending_verifications,
        verified_alumni=verified_alumni,
        total_students=total_students,
        pending_alumni=pending_alumni,
        all_users=all_users
    )


@admin_bp.route('/verify/<user_id>/approve', methods=['POST'])
@admin_required
def approve_alumni(user_id):
    try:
        alumni = Alumni.objects(id=user_id).first()
        if alumni:
            alumni.is_verified = True
            alumni.verified_at = datetime.utcnow()
            alumni.verified_by = current_user
            alumni.save()
            flash(f'{alumni.full_name} has been verified successfully!', 'success')
        else:
            flash('Alumni not found.', 'danger')
    except Exception as e:
        flash(f'Error verifying alumni: {str(e)}', 'danger')
    
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/verify/<user_id>/reject', methods=['POST'])
@admin_required
def reject_alumni(user_id):
    try:
        alumni = Alumni.objects(id=user_id).first()
        if alumni:
            alumni.delete()
            flash(f'Verification request for {alumni.full_name} has been rejected.', 'info')
        else:
            flash('Alumni not found.', 'danger')
    except Exception as e:
        flash(f'Error rejecting verification: {str(e)}', 'danger')
    
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/users/<user_id>/ban', methods=['POST'])
@admin_required
def ban_user(user_id):
    try:
        user = User.objects(id=user_id).first()
        if user:
            user.is_active = False
            user.save()
            flash(f'{user.full_name} has been banned.', 'warning')
        else:
            flash('User not found.', 'danger')
    except Exception as e:
        flash(f'Error banning user: {str(e)}', 'danger')
    
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/users/<user_id>/delete', methods=['POST'])
@admin_required
def delete_user(user_id):
    try:
        user = User.objects(id=user_id).first()
        if user:
            name = user.full_name
            user.delete()
            flash(f'{name} has been permanently deleted.', 'danger')
        else:
            flash('User not found.', 'danger')
    except Exception as e:
        flash(f'Error deleting user: {str(e)}', 'danger')
    
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/users/<user_id>/edit')
@admin_required
def edit_user(user_id):
    try:
        user = User.objects(id=user_id).first()
        if not user:
            flash('User not found.', 'danger')
            return redirect(url_for('admin.dashboard'))
        return render_template('admin/edit_user.html', user=user)
    except Exception as e:
        flash(f'Error loading user: {str(e)}', 'danger')
        return redirect(url_for('admin.dashboard'))


@admin_bp.route('/users/<user_id>/update', methods=['POST'])
@admin_required
def update_user(user_id):
    try:
        user = User.objects(id=user_id).first()
        if not user:
            flash('User not found.', 'danger')
            return redirect(url_for('admin.dashboard'))
        
        user.full_name = request.form.get('full_name', '').strip()
        user.email = request.form.get('email', '').strip()
        
        if hasattr(user, 'department'):
            user.department = request.form.get('department', '').strip()
        
        is_active = request.form.get('is_active') == 'on'
        user.is_active = is_active
        
        user.save()
        flash(f'{user.full_name} has been updated successfully!', 'success')
        return redirect(url_for('admin.dashboard'))
    
    except Exception as e:
        flash(f'Error updating user: {str(e)}', 'danger')
        return redirect(url_for('admin.dashboard'))
