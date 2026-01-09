from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from app.models import Student, Alumni, Admin, User
from datetime import datetime

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'alumni':
            return redirect(url_for('alumni.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        user = User.objects(email=email).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account has been deactivated. Please contact support.', 'danger')
                return redirect(url_for('auth.login'))
            
            login_user(user, remember=remember)
            user.last_login = datetime.utcnow()
            user.save()
            
            flash(f'Welcome back, {user.full_name}!', 'success')
            
            if user.role == 'student':
                return redirect(url_for('student.dashboard'))
            elif user.role == 'alumni':
                return redirect(url_for('alumni.dashboard'))
            elif user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'danger')
    
    return render_template('auth/login.html')


@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        role = request.form.get('role')
        
        if User.objects(email=email).first():
            flash('Email already registered. Please login instead.', 'warning')
            return redirect(url_for('auth.login'))
        
        try:
            if role == 'student':
                enrollment_number = request.form.get('enrollment_number')
                academic_year = request.form.get('academic_year')
                
                user = Student(
                    email=email,
                    full_name=full_name,
                    enrollment_number=enrollment_number,
                    academic_year=academic_year
                )
            
            elif role == 'alumni':
                graduation_year = request.form.get('academic_year')
                
                user = Alumni(
                    email=email,
                    full_name=full_name,
                    graduation_year=graduation_year
                )
            
            elif role == 'admin':
                user = Admin(
                    email=email,
                    full_name=full_name
                )
            
            else:
                flash('Invalid role selected.', 'danger')
                return redirect(url_for('auth.signup'))
            
            user.set_password(password)
            user.save()
            
            login_user(user)
            
            if role == 'alumni':
                flash('Account created! Please complete your profile. Your account will be verified by admin.', 'info')
            else:
                flash('Account created successfully! Welcome to Alumni Connect.', 'success')
            
            if role == 'student':
                return redirect(url_for('student.dashboard'))
            elif role == 'alumni':
                return redirect(url_for('alumni.dashboard'))
            elif role == 'admin':
                return redirect(url_for('admin.dashboard'))
        
        except Exception as e:
            flash(f'Error creating account: {str(e)}', 'danger')
            return redirect(url_for('auth.signup'))
    
    return render_template('auth/signup.html')


@auth_bp.route('/logout')
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('auth.login'))
