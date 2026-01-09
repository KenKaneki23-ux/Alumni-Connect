from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user
from app.decorators import student_required
from app.models import Alumni, Job, Event, MentorshipRequest
from datetime import datetime

student_bp = Blueprint('student', __name__)


@student_bp.route('/dashboard')
@student_required
def dashboard():
    active_applications = Job.objects(applicants=current_user).count()
    connected_mentors_count = len(current_user.connected_mentors)
    upcoming_events = Event.objects(attendees=current_user, date__gte=datetime.utcnow()).count()
    
    recent_jobs = Job.objects(applicants=current_user).order_by('-created_at').limit(5)
    
    mentors = current_user.connected_mentors[:3]
    
    suggested_mentors = Alumni.objects(
        is_verified=True,
        id__nin=[mentor.id for mentor in current_user.connected_mentors]
    ).limit(3)
    
    # Filter events and handle dangling references
    try:
        all_events = Event.objects(date__gte=datetime.utcnow()).order_by('date')
        events = []
        for event in all_events:
            try:
                _ = event.host.full_name
                events.append(event)
                if len(events) >= 2:
                    break
            except:
                continue
    except:
        events = []
    
    return render_template(
        'student/dashboard.html',
        active_applications=active_applications,
        connected_mentors_count=connected_mentors_count,
        upcoming_events=upcoming_events,
        recent_jobs=recent_jobs,
        mentors=mentors,
        suggested_mentors=suggested_mentors,
        events=events
    )


@student_bp.route('/mentors')
@student_required
def mentors():
    alumni_list = Alumni.objects(is_verified=True).order_by('-created_at')
    
    return render_template('student/mentors.html', alumni_list=alumni_list)


@student_bp.route('/profile')
@student_required
def profile():
    current_user.profile_strength = current_user.calculate_profile_strength()
    current_user.save()
    return render_template('student/profile.html')


@student_bp.route('/profile/edit')
@student_required
def profile_edit():
    return render_template('student/profile_edit.html')


@student_bp.route('/profile/update', methods=['POST'])
@student_required
def profile_update():
    try:
        current_user.headline = request.form.get('headline', '').strip()
        current_user.location = request.form.get('location', '').strip()
        current_user.phone = request.form.get('phone', '').strip()
        current_user.bio = request.form.get('bio', '').strip()
        
        current_user.department = request.form.get('department', '').strip()
        current_user.academic_year = request.form.get('academic_year', '').strip()
        current_user.education = request.form.get('education', '').strip()
        
        skills_input = request.form.get('skills', '').strip()
        if skills_input:
            current_user.skills = [s.strip() for s in skills_input.split(',') if s.strip()]
        
        current_user.projects = request.form.get('projects', '').strip()
        
        certs_input = request.form.get('certifications', '').strip()
        if certs_input:
            current_user.certifications = [c.strip() for c in certs_input.split(',') if c.strip()]
        
        current_user.github = request.form.get('github', '').strip()
        current_user.linkedin = request.form.get('linkedin', '').strip()
        current_user.portfolio = request.form.get('portfolio', '').strip()
        
        current_user.profile_strength = current_user.calculate_profile_strength()
        
        current_user.save()
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('student.profile'))
    
    except Exception as e:
        flash(f'Error updating profile: {str(e)}', 'danger')
        return redirect(url_for('student.profile_edit'))


@student_bp.route('/jobs')
@student_required
def jobs():
    # Filter jobs and handle dangling references
    try:
        all_jobs_query = Job.objects(is_active=True).order_by('-created_at')
        all_jobs = []
        for job in all_jobs_query:
            try:
                _ = job.posted_by.full_name
                all_jobs.append(job)
            except:
                continue
    except:
        all_jobs = []
    
    return render_template('student/jobs.html', jobs=all_jobs)


@student_bp.route('/events')
@student_required
def events():
    # Filter events and handle dangling references
    try:
        all_events = Event.objects(date__gte=datetime.utcnow()).order_by('date')
        upcoming = []
        for event in all_events:
            try:
                _ = event.host.full_name
                upcoming.append(event)
            except:
                continue
    except:
        upcoming = []
    
    return render_template('student/events.html', events=upcoming)


@student_bp.route('/connect/<alumni_id>', methods=['POST'])
@student_required
def send_connection_request(alumni_id):
    try:
        alumni = Alumni.objects(id=alumni_id).first()
        if not alumni:
            flash('Alumni not found.', 'danger')
            return redirect(url_for('student.mentors'))
        
        if not alumni.is_verified:
            flash('This alumni is not yet verified.', 'warning')
            return redirect(url_for('student.mentors'))
        
        if alumni in current_user.connected_mentors:
            flash(f'You are already connected with {alumni.full_name}.', 'info')
            return redirect(url_for('student.mentors'))
        
        existing_request = MentorshipRequest.objects(
            student=current_user,
            mentor=alumni,
            status='pending'
        ).first()
        
        if existing_request:
            flash(f'You already have a pending request with {alumni.full_name}.', 'info')
            return redirect(url_for('student.mentors'))
        
        message = request.form.get('message', '').strip()
        
        mentorship_request = MentorshipRequest(
            student=current_user,
            mentor=alumni,
            message=message if message else None,
            status='pending',
            created_at=datetime.utcnow()
        )
        mentorship_request.save()
        
        flash(f'Mentorship request sent to {alumni.full_name}! They will review it soon.', 'success')
        return redirect(url_for('student.mentors'))
    
    except Exception as e:
        flash(f'Error sending mentorship request: {str(e)}', 'danger')
        return redirect(url_for('student.mentors'))


