from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import User
from app import app, db
import re
import logging

logger = logging.getLogger(__name__)

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_username(username):
    """Validate username format"""
    # Username should be 3-20 characters, alphanumeric and underscores only
    pattern = r'^[a-zA-Z0-9_]{3,20}$'
    return re.match(pattern, username) is not None

def validate_password(password):
    """Validate password strength"""
    # Password should be at least 6 characters
    return len(password) >= 6

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('feed'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        
        if not username:
            errors.append('Username is required')
        elif not validate_username(username):
            errors.append('Username must be 3-20 characters, letters, numbers, and underscores only')
        elif User.query.filter_by(username=username).first():
            errors.append('Username already exists')
        
        if not email:
            errors.append('Email is required')
        elif not validate_email(email):
            errors.append('Invalid email format')
        elif User.query.filter_by(email=email).first():
            errors.append('Email already registered')
        
        if not password:
            errors.append('Password is required')
        elif not validate_password(password):
            errors.append('Password must be at least 6 characters')
        elif password != confirm_password:
            errors.append('Passwords do not match')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('signup.html')
        
        try:
            # Create new user
            user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password),
                reputation_score=50.0  # Initial reputation score
            )
            
            db.session.add(user)
            db.session.commit()
            
            # Automatically log in the user after successful registration
            login_user(user, remember=True)  # Remember the user for persistent login
            
            logger.info(f"New user registered and auto-logged in: {username}")
            flash(f'Welcome {username}! Your account has been created successfully.', 'success')
            return redirect(url_for('welcome'))
            
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('feed'))
    
    if request.method == 'POST':
        username_or_email = request.form.get('username_or_email', '').strip()
        password = request.form.get('password', '')
        remember_me = request.form.get('remember_me') == 'on'
        
        if not username_or_email or not password:
            flash('Please enter both username/email and password', 'error')
            return render_template('login.html')
        
        # Find user by username or email
        user = None
        if '@' in username_or_email:
            user = User.query.filter_by(email=username_or_email.lower()).first()
        else:
            user = User.query.filter_by(username=username_or_email).first()
        
        if user and check_password_hash(user.password_hash, password):
            # Always remember user for persistent login (30 days)
            login_user(user, remember=True)
            logger.info(f"User logged in: {user.username} (Remember: True)")
            
            flash(f'Welcome back, {user.username}!', 'success')
            
            # Redirect to next page or feed
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('feed'))
        else:
            flash('Invalid username/email or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    username = current_user.username
    logout_user()
    logger.info(f"User logged out: {username}")
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('login'))

@app.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change user password"""
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not check_password_hash(current_user.password_hash, current_password):
            flash('Current password is incorrect', 'error')
            return render_template('change_password.html')
        
        if not validate_password(new_password):
            flash('New password must be at least 6 characters', 'error')
            return render_template('change_password.html')
        
        if new_password != confirm_password:
            flash('New passwords do not match', 'error')
            return render_template('change_password.html')
        
        try:
            # Update password
            current_user.password_hash = generate_password_hash(new_password)
            db.session.commit()
            
            logger.info(f"Password changed for user: {current_user.username}")
            flash('Password changed successfully', 'success')
            return redirect(url_for('profile', username=current_user.username))
            
        except Exception as e:
            logger.error(f"Error changing password: {e}")
            db.session.rollback()
            flash('Error changing password. Please try again.', 'error')
    
    return render_template('change_password.html')

def init_auth_routes():
    """Initialize authentication routes"""
    logger.info("Authentication routes initialized")