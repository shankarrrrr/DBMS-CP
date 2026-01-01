"""
Admin routes for the Bank Management System.
Handles admin dashboard, employee management, customer overview, and transaction monitoring.
"""

from flask import render_template, request, redirect, url_for, flash, session, jsonify
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import func
from decimal import Decimal
from models import db, User, Transaction, Employee
from routes import admin_bp
from routes.auth import admin_required
from utils import sanitize_input, sanitize_numeric


@admin_bp.route('/dashboard')
@admin_required
def admin_dashboard():
    """
    Display admin dashboard with system statistics.
    
    Shows:
    - Total count of registered customers
    - Total count of employees
    - Total count of all transactions
    - Bar chart showing employee salary distribution
    
    Requirements: 9.1, 9.2, 9.3, 9.4, 9.5
    """
    try:
        # Count total customers
        total_customers = User.query.filter_by(role='customer').count()
        
        # Count total employees
        total_employees = Employee.query.count()
        
        # Count total transactions
        total_transactions = Transaction.query.count()
        
        return render_template('admin_dashboard.html',
                             total_customers=total_customers,
                             total_employees=total_employees,
                             total_transactions=total_transactions)
    
    except Exception as e:
        flash('Error loading dashboard data.', 'danger')
        return render_template('admin_dashboard.html',
                             total_customers=0,
                             total_employees=0,
                             total_transactions=0)


@admin_bp.route('/employees', methods=['GET', 'POST', 'DELETE'])
@admin_required
def employees():
    """
    Manage employee records.
    
    GET: Display all employees in a table
    POST: Add a new employee
    DELETE: Remove an employee by ID
    
    Requirements: 10.1, 10.2, 10.3, 10.4, 10.5
    """
    if request.method == 'POST':
        # Add new employee
        try:
            # Sanitize inputs to prevent XSS (Requirement 14.5)
            name = sanitize_input(request.form.get('name', ''), max_length=100)
            role = sanitize_input(request.form.get('role', ''), max_length=100)
            salary_str = sanitize_numeric(request.form.get('salary', ''), allow_negative=False, allow_decimal=True)
            
            # Validate form data
            if not all([name, role, salary_str]):
                flash('All fields are required.', 'danger')
                return redirect(url_for('admin.employees'))
            
            # Validate name length
            if len(name) < 2 or len(name) > 100:
                flash('Name must be between 2 and 100 characters.', 'danger')
                return redirect(url_for('admin.employees'))
            
            # Validate role length
            if len(role) < 2 or len(role) > 100:
                flash('Role must be between 2 and 100 characters.', 'danger')
                return redirect(url_for('admin.employees'))
            
            # Validate salary
            try:
                salary = Decimal(salary_str)
                if salary < 0:
                    flash('Salary cannot be negative.', 'danger')
                    return redirect(url_for('admin.employees'))
                if salary > Decimal('10000000'):
                    flash('Salary cannot exceed $10,000,000.', 'danger')
                    return redirect(url_for('admin.employees'))
                # Validate decimal places
                if salary.as_tuple().exponent < -2:
                    flash('Salary cannot have more than 2 decimal places.', 'danger')
                    return redirect(url_for('admin.employees'))
            except (ValueError, TypeError):
                flash('Invalid salary format. Please enter a valid number.', 'danger')
                return redirect(url_for('admin.employees'))
            
            # Create new employee
            new_employee = Employee(
                name=name,
                role=role,
                salary=salary
            )
            
            db.session.add(new_employee)
            db.session.commit()
            
            flash(f'Employee {name} added successfully!', 'success')
            return redirect(url_for('admin.employees'))
            
        except SQLAlchemyError as e:
            db.session.rollback()
            flash('Error adding employee. Please try again.', 'danger')
            return redirect(url_for('admin.employees'))
        except Exception as e:
            db.session.rollback()
            flash('An unexpected error occurred. Please try again.', 'danger')
            return redirect(url_for('admin.employees'))
    
    elif request.method == 'DELETE':
        # Delete employee
        try:
            emp_id = request.args.get('emp_id')
            
            if not emp_id:
                return jsonify({'error': 'Employee ID is required'}), 400
            
            employee = Employee.query.get(emp_id)
            
            if not employee:
                return jsonify({'error': 'Employee not found'}), 404
            
            db.session.delete(employee)
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Employee deleted successfully'}), 200
            
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({'error': 'Error deleting employee'}), 500
    
    # GET request - display all employees
    try:
        all_employees = Employee.query.order_by(Employee.emp_id).all()
        return render_template('employees.html', employees=all_employees)
    except Exception as e:
        flash('Error loading employees.', 'danger')
        return render_template('employees.html', employees=[])


@admin_bp.route('/customers')
@admin_required
def customers():
    """
    Display all customer accounts.
    
    Shows customer details including:
    - User ID, name, email, phone
    - Account number, balance
    - Registration date
    
    Requirements: 11.1, 11.2, 11.3, 11.4, 11.5
    """
    try:
        # Get all customers ordered by user_id
        all_customers = User.query.filter_by(role='customer')\
            .order_by(User.user_id.asc())\
            .all()
        
        return render_template('customers.html', customers=all_customers)
    
    except Exception as e:
        flash('Error loading customers.', 'danger')
        return render_template('customers.html', customers=[])


@admin_bp.route('/transactions')
@admin_required
def admin_transactions():
    """
    Display all system transactions from all customers.
    
    Shows transaction details including:
    - Transaction ID, user ID, type
    - Amount, timestamp, balance after
    - Details
    
    Ordered by timestamp (most recent first).
    
    Requirements: 12.1, 12.2, 12.3, 12.4, 12.5
    """
    try:
        # Get all transactions ordered by timestamp descending
        all_transactions = Transaction.query\
            .order_by(Transaction.timestamp.desc())\
            .all()
        
        return render_template('admin_transactions.html', transactions=all_transactions)
    
    except Exception as e:
        flash('Error loading transactions.', 'danger')
        return render_template('admin_transactions.html', transactions=[])


@admin_bp.route('/chart-data')
@admin_required
def admin_chart_data():
    """
    Return JSON data for admin employee salary chart.
    
    Returns employee names and salaries formatted for Chart.js bar chart.
    
    Requirements: 13.2, 13.3, 13.4
    """
    try:
        # Get all employees
        employees = Employee.query.order_by(Employee.emp_id).all()
        
        # Format data for Chart.js
        labels = []
        data = []
        
        for employee in employees:
            labels.append(employee.name)
            data.append(float(employee.salary))
        
        return jsonify({
            'labels': labels,
            'data': data
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to load chart data'}), 500
