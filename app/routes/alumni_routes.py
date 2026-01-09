from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user
from app.decorators import alumni_required, verified_alumni_required
from app.models import MentorshipRequest, Job, Event, User, Student
from datetime import datetime

alumni_bp = Blueprint('alumni', __name__)


@alumni_bp.route('/dashboard')
@alumni_required
def dashboard():
    if current_user.is_verified:
        pending_requests = MentorshipRequest.objects(mentor=current_user, status='pending').count()
        active_jobs = Job.objects(posted_by=current_user, is_active=True).count()
    else:
        pending_requests = 0
        active_jobs = 0
    
    # Filter mentorship requests and handle dangling references
    try:
        all_requests = MentorshipRequest.objects(mentor=current_user, status='pending').order_by('-created_at')
        mentorship_requests = []
        for req in all_requests:
            try:
                # Try to access the student to check if it exists
                _ = req.student.full_name
                mentorship_requests.append(req)
                if len(mentorship_requests) >= 4:
                    break
            except:
                # Skip requests with deleted students
                continue
    except:
        mentorship_requests = []
    
    job_postings = Job.objects(posted_by=current_user).order_by('-created_at').limit(2)
    
    # Filter upcoming events and handle dangling references
    try:
        all_events = Event.objects(date__gte=datetime.utcnow()).order_by('date')
        upcoming_events = []
        for event in all_events:
            try:
                # Try to access the host to check if it exists
                _ = event.host.full_name
                upcoming_events.append(event)
                if len(upcoming_events) >= 2:
                    break
            except:
                # Skip events with deleted hosts
                continue
    except:
        upcoming_events = []
    
    return render_template(
        'alumni/dashboard.html',
        pending_requests=pending_requests,
        active_jobs=active_jobs,
        mentorship_requests=mentorship_requests,
        job_postings=job_postings,
        upcoming_events=upcoming_events
    )



@alumni_bp.route('/mentorship')
@alumni_required
def mentorship():
    status_filter = request.args.get('status', 'all')
    
    # Filter requests and handle dangling references
    try:
        if status_filter == 'all':
            all_requests = MentorshipRequest.objects(mentor=current_user).order_by('-created_at')
        else:
            all_requests = MentorshipRequest.objects(mentor=current_user, status=status_filter).order_by('-created_at')
        
        requests = []
        for req in all_requests:
            try:
                # Try to access the student to check if it exists
                _ = req.student.full_name
                requests.append(req)
            except:
                # Skip requests with deleted students
                continue
    except:
        requests = []
    
    pending_count = MentorshipRequest.objects(mentor=current_user, status='pending').count()
    accepted_count = MentorshipRequest.objects(mentor=current_user, status='accepted').count()
    declined_count = MentorshipRequest.objects(mentor=current_user, status='declined').count()
    
    return render_template(
        'alumni/mentorship.html',
        requests=requests,
        status_filter=status_filter,
        pending_count=pending_count,
        accepted_count=accepted_count,
        declined_count=declined_count
    )


@alumni_bp.route('/mentorship/accept/<request_id>', methods=['POST'])
@alumni_required
def accept_mentorship(request_id):
    try:
        mentorship_request = MentorshipRequest.objects(id=request_id).first()
        
        if not mentorship_request:
            flash('Mentorship request not found.', 'danger')
            return redirect(url_for('alumni.mentorship'))
        
        if mentorship_request.mentor.id != current_user.id:
            flash('You do not have permission to accept this request.', 'danger')
            return redirect(url_for('alumni.mentorship'))
        
        mentorship_request.status = 'accepted'
        mentorship_request.responded_at = datetime.utcnow()
        mentorship_request.save()
        
        student = mentorship_request.student
        if current_user not in student.connected_mentors:
            student.connected_mentors.append(current_user)
            student.save()
        
        flash(f'You are now mentoring {student.full_name}!', 'success')
        
    except Exception as e:
        flash('Error accepting mentorship request.', 'danger')
    
    return redirect(url_for('alumni.mentorship'))


@alumni_bp.route('/mentorship/decline/<request_id>', methods=['POST'])
@alumni_required
def decline_mentorship(request_id):
    try:
        mentorship_request = MentorshipRequest.objects(id=request_id).first()
        
        if not mentorship_request:
            flash('Mentorship request not found.', 'danger')
            return redirect(url_for('alumni.mentorship'))
        
        if mentorship_request.mentor.id != current_user.id:
            flash('You do not have permission to decline this request.', 'danger')
            return redirect(url_for('alumni.mentorship'))
        
        mentorship_request.status = 'declined'
        mentorship_request.responded_at = datetime.utcnow()
        mentorship_request.save()
        
        flash('Mentorship request declined.', 'info')
        
    except Exception as e:
        flash('Error declining mentorship request.', 'danger')
    
    return redirect(url_for('alumni.mentorship'))



@alumni_bp.route('/jobs')
@alumni_required
def jobs():
    status_filter = request.args.get('status', 'all')
    
    if status_filter == 'active':
        job_postings = Job.objects(posted_by=current_user, is_active=True).order_by('-created_at')
    elif status_filter == 'closed':
        job_postings = Job.objects(posted_by=current_user, is_active=False).order_by('-created_at')
    else:
        job_postings = Job.objects(posted_by=current_user).order_by('-created_at')
    
    active_count = Job.objects(posted_by=current_user, is_active=True).count()
    closed_count = Job.objects(posted_by=current_user, is_active=False).count()
    
    return render_template(
        'alumni/jobs.html',
        jobs=job_postings,
        status_filter=status_filter,
        active_count=active_count,
        closed_count=closed_count
    )


@alumni_bp.route('/jobs/new', methods=['GET', 'POST'])
@verified_alumni_required
def post_job():
    if request.method == 'POST':
        try:
            title = request.form.get('title', '').strip()
            company = request.form.get('company', '').strip()
            description = request.form.get('description', '').strip()
            requirements = request.form.get('requirements', '').strip()
            job_type = request.form.get('job_type')
            location = request.form.get('location', '').strip()
            is_remote = request.form.get('is_remote') == 'on'
            salary_range = request.form.get('salary_range', '').strip()
            deadline_str = request.form.get('deadline', '').strip()
            
            if not title or not company or not description or not job_type:
                flash('Please fill in all required fields.', 'danger')
                return redirect(url_for('alumni.post_job'))
            
            deadline = None
            if deadline_str:
                try:
                    deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
                except ValueError:
                    flash('Invalid deadline date format.', 'danger')
                    return redirect(url_for('alumni.post_job'))
            
            job = Job(
                title=title,
                company=company,
                description=description,
                requirements=requirements if requirements else None,
                job_type=job_type,
                location=location if location else None,
                is_remote=is_remote,
                salary_range=salary_range if salary_range else None,
                deadline=deadline,
                posted_by=current_user,
                is_active=True
            )
            job.save()
            
            flash(f'Job posting "{title}" created successfully!', 'success')
            return redirect(url_for('alumni.jobs'))
            
        except Exception as e:
            flash('Error creating job posting. Please try again.', 'danger')
            return redirect(url_for('alumni.post_job'))
    
    return render_template('alumni/post_job.html')


@alumni_bp.route('/jobs/edit/<job_id>', methods=['GET', 'POST'])
@verified_alumni_required
def edit_job(job_id):
    try:
        job = Job.objects(id=job_id).first()
        
        if not job:
            flash('Job posting not found.', 'danger')
            return redirect(url_for('alumni.jobs'))
        
        if job.posted_by.id != current_user.id:
            flash('You do not have permission to edit this job.', 'danger')
            return redirect(url_for('alumni.jobs'))
        
        if request.method == 'POST':
            job.title = request.form.get('title', '').strip()
            job.company = request.form.get('company', '').strip()
            job.description = request.form.get('description', '').strip()
            job.requirements = request.form.get('requirements', '').strip()
            job.job_type = request.form.get('job_type')
            job.location = request.form.get('location', '').strip()
            job.is_remote = request.form.get('is_remote') == 'on'
            job.salary_range = request.form.get('salary_range', '').strip()
            deadline_str = request.form.get('deadline', '').strip()
            
            if not job.title or not job.company or not job.description or not job.job_type:
                flash('Please fill in all required fields.', 'danger')
                return render_template('alumni/post_job.html', job=job, edit_mode=True)
            
            if deadline_str:
                try:
                    job.deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
                except ValueError:
                    flash('Invalid deadline date format.', 'danger')
                    return render_template('alumni/post_job.html', job=job, edit_mode=True)
            else:
                job.deadline = None
            
            job.save()
            flash(f'Job posting "{job.title}" updated successfully!', 'success')
            return redirect(url_for('alumni.jobs'))
        
        return render_template('alumni/post_job.html', job=job, edit_mode=True)
        
    except Exception as e:
        flash('Error editing job posting.', 'danger')
        return redirect(url_for('alumni.jobs'))


@alumni_bp.route('/jobs/delete/<job_id>', methods=['POST'])
@verified_alumni_required
def delete_job(job_id):
    try:
        job = Job.objects(id=job_id).first()
        
        if not job:
            flash('Job posting not found.', 'danger')
            return redirect(url_for('alumni.jobs'))
        
        if job.posted_by.id != current_user.id:
            flash('You do not have permission to delete this job.', 'danger')
            return redirect(url_for('alumni.jobs'))
        
        job_title = job.title
        job.delete()
        flash(f'Job posting "{job_title}" deleted successfully.', 'success')
        
    except Exception as e:
        flash('Error deleting job posting.', 'danger')
    
    return redirect(url_for('alumni.jobs'))


@alumni_bp.route('/jobs/toggle/<job_id>', methods=['POST'])
@verified_alumni_required
def toggle_job(job_id):
    try:
        job = Job.objects(id=job_id).first()
        
        if not job:
            flash('Job posting not found.', 'danger')
            return redirect(url_for('alumni.jobs'))
        
        if job.posted_by.id != current_user.id:
            flash('You do not have permission to modify this job.', 'danger')
            return redirect(url_for('alumni.jobs'))
        
        job.is_active = not job.is_active
        job.save()
        
        status = 'activated' if job.is_active else 'closed'
        flash(f'Job posting "{job.title}" {status}.', 'success')
        
    except Exception as e:
        flash('Error updating job status.', 'danger')
    
    return redirect(url_for('alumni.jobs'))



@alumni_bp.route('/events')
@alumni_required
def events():
    hosted_events = Event.objects(host=current_user).order_by('-date')
    
    # Filter upcoming events and handle dangling references
    try:
        all_events = Event.objects(date__gte=datetime.utcnow()).order_by('date')
        upcoming_events = []
        for event in all_events:
            try:
                # Try to access the host to check if it exists
                _ = event.host.full_name
                upcoming_events.append(event)
            except:
                # Skip events with deleted hosts
                continue
    except:
        upcoming_events = []
    
    return render_template(
        'alumni/events.html',
        hosted_events=hosted_events,
        upcoming_events=upcoming_events
    )


@alumni_bp.route('/events/new', methods=['GET', 'POST'])
@verified_alumni_required
def post_event():
    if request.method == 'POST':
        try:
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            event_type = request.form.get('event_type')
            date_str = request.form.get('date', '').strip()
            time_str = request.form.get('time', '').strip()
            location = request.form.get('location', '').strip()
            is_online = request.form.get('is_online') == 'on'
            meeting_link = request.form.get('meeting_link', '').strip()
            max_attendees_str = request.form.get('max_attendees', '').strip()
            
            if not title or not description or not event_type or not date_str:
                flash('Please fill in all required fields.', 'danger')
                return redirect(url_for('alumni.post_event'))
            
            try:
                if time_str:
                    event_datetime = datetime.strptime(f'{date_str} {time_str}', '%Y-%m-%d %H:%M')
                else:
                    event_datetime = datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                flash('Invalid date or time format.', 'danger')
                return redirect(url_for('alumni.post_event'))
            
            max_attendees = None
            if max_attendees_str:
                try:
                    max_attendees = int(max_attendees_str)
                except ValueError:
                    flash('Invalid max attendees value.', 'danger')
                    return redirect(url_for('alumni.post_event'))
            
            event = Event(
                title=title,
                description=description,
                event_type=event_type,
                date=event_datetime,
                location=location if location else None,
                is_online=is_online,
                meeting_link=meeting_link if meeting_link else None,
                max_attendees=max_attendees,
                host=current_user
            )
            event.save()
            
            flash(f'Event "{title}" created successfully!', 'success')
            return redirect(url_for('alumni.events'))
            
        except Exception as e:
            flash('Error creating event. Please try again.', 'danger')
            return redirect(url_for('alumni.post_event'))
    
    return render_template('alumni/post_event.html')


@alumni_bp.route('/events/edit/<event_id>', methods=['GET', 'POST'])
@verified_alumni_required
def edit_event(event_id):
    try:
        event = Event.objects(id=event_id).first()
        
        if not event:
            flash('Event not found.', 'danger')
            return redirect(url_for('alumni.events'))
        
        if event.host.id != current_user.id:
            flash('You do not have permission to edit this event.', 'danger')
            return redirect(url_for('alumni.events'))
        
        if request.method == 'POST':
            event.title = request.form.get('title', '').strip()
            event.description = request.form.get('description', '').strip()
            event.event_type = request.form.get('event_type')
            date_str = request.form.get('date', '').strip()
            time_str = request.form.get('time', '').strip()
            event.location = request.form.get('location', '').strip()
            event.is_online = request.form.get('is_online') == 'on'
            event.meeting_link = request.form.get('meeting_link', '').strip()
            max_attendees_str = request.form.get('max_attendees', '').strip()
            
            if not event.title or not event.description or not event.event_type or not date_str:
                flash('Please fill in all required fields.', 'danger')
                return render_template('alumni/post_event.html', event=event, edit_mode=True)
            
            try:
                if time_str:
                    event.date = datetime.strptime(f'{date_str} {time_str}', '%Y-%m-%d %H:%M')
                else:
                    event.date = datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                flash('Invalid date or time format.', 'danger')
                return render_template('alumni/post_event.html', event=event, edit_mode=True)
            
            if max_attendees_str:
                try:
                    event.max_attendees = int(max_attendees_str)
                except ValueError:
                    flash('Invalid max attendees value.', 'danger')
                    return render_template('alumni/post_event.html', event=event, edit_mode=True)
            else:
                event.max_attendees = None
            
            event.save()
            flash(f'Event "{event.title}" updated successfully!', 'success')
            return redirect(url_for('alumni.events'))
        
        return render_template('alumni/post_event.html', event=event, edit_mode=True)
        
    except Exception as e:
        flash('Error editing event.', 'danger')
        return redirect(url_for('alumni.events'))


@alumni_bp.route('/events/delete/<event_id>', methods=['POST'])
@verified_alumni_required
def delete_event(event_id):
    try:
        event = Event.objects(id=event_id).first()
        
        if not event:
            flash('Event not found.', 'danger')
            return redirect(url_for('alumni.events'))
        
        if event.host.id != current_user.id:
            flash('You do not have permission to delete this event.', 'danger')
            return redirect(url_for('alumni.events'))
        
        event_title = event.title
        event.delete()
        flash(f'Event "{event_title}" deleted successfully.', 'success')
        
    except Exception as e:
        flash('Error deleting event.', 'danger')
    
    return redirect(url_for('alumni.events'))



@alumni_bp.route('/profile')
@alumni_required
def profile():
    jobs_posted = Job.objects(posted_by=current_user).count()
    events_hosted = Event.objects(host=current_user).count()
    mentees_count = MentorshipRequest.objects(mentor=current_user, status='accepted').count()
    
    return render_template(
        'alumni/profile.html',
        jobs_posted=jobs_posted,
        events_hosted=events_hosted,
        mentees_count=mentees_count
    )


@alumni_bp.route('/settings', methods=['GET', 'POST'])
@alumni_required
def settings():
    if request.method == 'POST':
        try:
            full_name = request.form.get('full_name', '').strip()
            company = request.form.get('company', '').strip()
            position = request.form.get('position', '').strip()
            linkedin = request.form.get('linkedin', '').strip()
            website = request.form.get('website', '').strip()
            bio = request.form.get('bio', '').strip()
            
            if full_name:
                current_user.full_name = full_name
            if company:
                current_user.company = company
            if position:
                current_user.position = position
            if linkedin:
                current_user.linkedin = linkedin
            if website:
                current_user.website = website
            if bio:
                current_user.bio = bio
            
            current_user.save()
            flash('Settings updated successfully!', 'success')
            
        except Exception as e:
            flash('Error updating settings.', 'danger')
        
        return redirect(url_for('alumni.settings'))
    
    return render_template('alumni/settings.html')
