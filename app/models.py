from mongoengine import (
    Document, StringField, EmailField, BooleanField, 
    DateTimeField, IntField, ListField, ReferenceField
)
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin


class User(Document, UserMixin):
    meta = {
        'allow_inheritance': True,
        'collection': 'users',
        'indexes': ['email', 'role']
    }
    
    email = EmailField(required=True, unique=True)
    password_hash = StringField(required=True)
    full_name = StringField(required=True, max_length=100)
    role = StringField(required=True, choices=['student', 'alumni', 'admin'])
    
    is_active = BooleanField(default=True)
    created_at = DateTimeField(default=datetime.utcnow)
    last_login = DateTimeField()
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        return str(self.id)
    
    def __repr__(self):
        return f'<User {self.email}>'


class Student(User):
    meta = {
        'indexes': [
            {'fields': ['enrollment_number'], 'unique': True, 'sparse': True}
        ]
    }
    
    enrollment_number = StringField(required=True, max_length=50)
    academic_year = StringField(max_length=10)
    department = StringField(max_length=100)
    
    profile_photo = StringField()
    headline = StringField(max_length=120)
    location = StringField(max_length=100)
    phone = StringField(max_length=20)
    bio = StringField(max_length=500)
    
    skills = ListField(StringField(max_length=50))
    
    github = StringField(max_length=200)
    linkedin = StringField(max_length=200)
    portfolio = StringField(max_length=200)
    
    education = StringField(max_length=500)
    
    projects = StringField(max_length=1000)
    
    certifications = ListField(StringField(max_length=200))
    
    resume = StringField()
    profile_strength = IntField(default=30, min_value=0, max_value=100)
    
    connected_mentors = ListField(ReferenceField('Alumni'))
    
    def calculate_profile_strength(self):
        strength = 0
        
        if self.full_name: strength += 5
        if self.email: strength += 5
        if self.headline: strength += 10
        if self.location: strength += 5
        if self.phone: strength += 5
        
        if self.bio: strength += 15
        if self.skills and len(self.skills) > 0: strength += 10
        if self.education: strength += 10
        if self.projects: strength += 5
        
        if self.profile_photo: strength += 10
        if self.github or self.linkedin or self.portfolio: strength += 10
        if self.certifications and len(self.certifications) > 0: strength += 5
        if self.resume: strength += 5
        
        return min(strength, 100)
    
    def __init__(self, *args, **kwargs):
        super(Student, self).__init__(*args, **kwargs)
        self.role = 'student'


class Alumni(User):
    graduation_year = StringField(required=True, max_length=4)
    department = StringField(max_length=100)
    company = StringField(max_length=100)
    position = StringField(max_length=100)
    
    linkedin = StringField(max_length=200)
    website = StringField(max_length=200)
    
    bio = StringField(max_length=500)
    expertise = ListField(StringField(max_length=50))
    
    is_verified = BooleanField(default=False)
    verification_proof = StringField()
    verified_at = DateTimeField()
    verified_by = ReferenceField('Admin')
    
    def __init__(self, *args, **kwargs):
        super(Alumni, self).__init__(*args, **kwargs)
        self.role = 'alumni'


class Admin(User):
    admin_level = StringField(default='moderator', choices=['moderator', 'superadmin'])
    
    def __init__(self, *args, **kwargs):
        super(Admin, self).__init__(*args, **kwargs)
        self.role = 'admin'


class Job(Document):
    meta = {'collection': 'jobs', 'indexes': ['-created_at', 'posted_by']}
    
    title = StringField(required=True, max_length=200)
    company = StringField(required=True, max_length=100)
    description = StringField(required=True)
    requirements = StringField()
    
    job_type = StringField(required=True, choices=['full-time', 'internship', 'part-time', 'contract'])
    location = StringField(max_length=200)
    is_remote = BooleanField(default=False)
    
    salary_range = StringField(max_length=100)
    
    posted_by = ReferenceField('Alumni', required=True)
    applicants = ListField(ReferenceField('Student'))
    
    is_active = BooleanField(default=True)
    created_at = DateTimeField(default=datetime.utcnow)
    deadline = DateTimeField()
    
    def __repr__(self):
        return f'<Job {self.title} at {self.company}>'


class Event(Document):
    meta = {'collection': 'events', 'indexes': ['-date', 'host']}
    
    title = StringField(required=True, max_length=200)
    description = StringField(required=True)
    event_type = StringField(required=True, choices=['webinar', 'workshop', 'reunion', 'seminar', 'networking'])
    
    date = DateTimeField(required=True)
    location = StringField(max_length=200)
    is_online = BooleanField(default=False)
    meeting_link = StringField(max_length=500)
    
    max_attendees = IntField()
    
    host = ReferenceField('User', required=True)
    attendees = ListField(ReferenceField('User'))
    
    created_at = DateTimeField(default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Event {self.title}>'


class MentorshipRequest(Document):
    meta = {'collection': 'mentorship_requests', 'indexes': ['student', 'mentor', '-created_at']}
    
    student = ReferenceField('Student', required=True)
    mentor = ReferenceField('Alumni', required=True)
    
    message = StringField(max_length=1000)
    status = StringField(required=True, choices=['pending', 'accepted', 'declined'], default='pending')
    
    created_at = DateTimeField(default=datetime.utcnow)
    responded_at = DateTimeField()
    
    def __repr__(self):
        return f'<MentorshipRequest from {self.student.full_name} to {self.mentor.full_name}>'


class Message(Document):
    meta = {'collection': 'messages', 'indexes': ['sender', 'recipient', '-created_at']}
    
    sender = ReferenceField('User', required=True)
    recipient = ReferenceField('User', required=True)
    
    subject = StringField(max_length=200)
    content = StringField(required=True, max_length=5000)
    
    is_read = BooleanField(default=False)
    created_at = DateTimeField(default=datetime.utcnow)
    read_at = DateTimeField()
    
    def __repr__(self):
        return f'<Message from {self.sender.full_name} to {self.recipient.full_name}>'
