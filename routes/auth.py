"""
Authentication routes for the Bank Management System.
Handles user registration, login, logout, and access control.
"""

from flask import render_template, request, redirect, url_for, flash, session, abort
from functools import wraps
from sqlalchemy.exc import SQLAlchemyError
from models import db, User
from routes import auth_bp
from utils import (
    sanitize_input, sanitize_email, 
    validate_email_format, validate_phone_format
)


def login_required(f):
    """
    Decorator to protect routes that require authentication.
    Redirects to login page if user is not authenticated.
    
    Args:
        f: The route function to wrap
        
    Returns:
        Wrapped function that checks authentication
        
    Requirements: 14.1, 14.3
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """
    Decorator to protect routes that require admin privileges.
    Returns 401 error if user is not an admin.
    
    Args:
        f: The route function to wrap
        
    Returns:
        Wrapped function that checks admin role
        
    Requirements: 14.2, 14.4
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        
        if session.get('role') != 'admin':
            abort(401)
        
        return f(*args, **kwargs)
    return decorated_function


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    Handle user registration.
    
    GET: Display registration form
    POST: Process registration form and create new user account
    
    Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 16.4, 14.5
    """
    # Redirect if already logged in
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin.admin_dashboard'))
        return redirect(url_for('customer.dashboard'))
    
    if request.method == 'POST':
        # Get form data and sanitize to prevent XSS (Requirement 14.5)
        name = sanitize_input(request.form.get('name', ''), max_length=100)
        email = sanitize_email(request.form.get('email', ''))
        phone = sanitize_input(request.form.get('phone', ''), max_length=15)
        password = request.form.get('password', '')  # Don't sanitize password (will be hashed)
        initial_deposit = request.form.get('initial_deposit', '0').strip()
        
        # Validate all required fields are present
        if not all([name, email, phone, password, initial_deposit]):
            flash('All fields are required.', 'danger')
            return render_template('register.html')
        
        # Validate name length
        if len(name) < 2 or len(name) > 100:
            flash('Name must be between 2 and 100 characters.', 'danger')
            return render_template('register.html')
        
        # Validate email format using utility function
        if not validate_email_format(email):
            flash('Please enter a valid email address.', 'danger')
            return render_template('register.html')
        
        # Validate phone number format using utility function
        if not validate_phone_format(phone):
            flash('Please enter a valid phone number (10-15 digits).', 'danger')
            return render_template('register.html')
        
        # Validate password length and complexity
        if len(password) < 8:
            flash('Password must be at least 8 characters long.', 'danger')
            return render_template('register.html')
        
        if len(password) > 128:
            flash('Password must not exceed 128 characters.', 'danger')
            return render_template('register.html')
        
        # Validate initial deposit
        try:
            initial_deposit = float(initial_deposit)
            if initial_deposit < 0:
                flash('Initial deposit cannot be negative.', 'danger')
                return render_template('register.html')
            if initial_deposit > 1000000:
                flash('Initial deposit cannot exceed $1,000,000.', 'danger')
                return render_template('register.html')
        except ValueError:
            flash('Invalid initial deposit amount. Please enter a valid number.', 'danger')
            return render_template('register.html')
        
        # Check if email already exists (Requirement 16.4)
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please use a different email or log in.', 'danger')
            return render_template('register.html')
        
        try:
            # Generate unique account number (Requirement 1.2)
            account_number = User.generate_account_number()
            
            # Create new user
            new_user = User(
                name=name,
                email=email,
                phone=phone,
                account_number=account_number,
                balance=initial_deposit,
                role='customer'
            )
            
            # Hash and set password (Requirement 1.3, 14.1)
            new_user.set_password(password)
            
            # Add to database
            db.session.add(new_user)
            db.session.commit()
            
            flash(f'Registration successful! Your account number is {account_number}. Please log in.', 'success')
            return redirect(url_for('auth.login'))
            
        except SQLAlchemyError as e:
            db.session.rollback()
            flash('An error occurred during registration. Please try again.', 'danger')
            return render_template('register.html')
        except Exception as e:
            db.session.rollback()
            flash('An unexpected error occurred. Please try again.', 'danger')
            return render_template('register.html')
    
    # GET request - display registration form
    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
@auth_bp.route('/', methods=['GET', 'POST'])
def login():
    """
    Handle user login.
    
    GET: Display login form
    POST: Process login credentials and create session
    
    Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 16.3, 14.5
    """
    # Redirect if already logged in
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin.admin_dashboard'))
        return redirect(url_for('customer.dashboard'))
    
    if request.method == 'POST':
        # Get form data and sanitize to prevent XSS (Requirement 14.5)
        email = sanitize_email(request.form.get('email', ''))
        password = request.form.get('password', '')  # Don't sanitize password (will be checked against hash)
        
        # Validate form data
        if not email or not password:
            flash('Email and password are required.', 'danger')
            return render_template('login.html')
        
        # Validate email format using utility function
        if not validate_email_format(email):
            flash('Please enter a valid email address.', 'danger')
            return render_template('login.html')
        
        # Validate password length
        if len(password) < 8 or len(password) > 128:
            flash('Invalid email or password. Please try again.', 'danger')
            return render_template('login.html')
        
        try:
            # Query user by email
            user = User.query.filter_by(email=email).first()
            
            # Verify user exists and password is correct (Requirement 2.2, 16.3)
            if user and user.check_password(password):
                # Create secure session (Requirement 3.1, 14.2)
                session['user_id'] = user.user_id
                session['role'] = user.role
                session['name'] = sanitize_input(user.name, max_length=100)  # Sanitize before storing in session
                session.permanent = True  # Enable session timeout
                
                flash(f'Welcome back, {user.name}!', 'success')
                
                # Redirect based on role (Requirement 2.3, 2.4)
                if user.role == 'admin':
                    return redirect(url_for('admin.admin_dashboard'))
                else:
                    return redirect(url_for('customer.dashboard'))
            else:
                # Invalid credentials (Requirement 16.3)
                flash('Invalid email or password. Please try again.', 'danger')
                return render_template('login.html')
        
        except SQLAlchemyError as e:
            db.session.rollback()
            flash('An error occurred. Please try again.', 'danger')
            return render_template('login.html')
        except Exception as e:
            flash('An unexpected error occurred. Please try again.', 'danger')
            return render_template('login.html')
    
    # GET request - display login form
    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    """
    Handle user logout.
    Clears session data and redirects to login page.
    
    Requirements: 3.3, 14.2
    """
    # Get user name before clearing session
    user_name = session.get('name', 'User')
    
    # Clear all session data (Requirement 3.3, 14.2)
    session.clear()
    
    flash(f'Goodbye, {user_name}! You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))
