"""
Customer routes for the Bank Management System.
Handles customer dashboard, transactions, deposits, withdrawals, and transfers.
"""

from flask import render_template, request, redirect, url_for, flash, session, jsonify
from sqlalchemy.exc import SQLAlchemyError
from decimal import Decimal
from models import db, User, Transaction
from routes import customer_bp
from routes.auth import login_required
from utils import sanitize_numeric, validate_account_number


@customer_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Display customer dashboard with account info and recent transactions.
    
    Shows:
    - Account information (name, account number, balance)
    - Last 6 transactions
    - Quick action buttons for deposit, withdraw, transfer
    
    Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 14.1, 14.4
    """
    # Ensure user is a customer (Requirement 14.1, 14.4)
    if session.get('role') != 'customer':
        flash('Access denied. Customers only.', 'danger')
        return redirect(url_for('admin.admin_dashboard'))
    
    # Get current user and validate ownership (Requirement 14.4)
    user = User.query.get(session['user_id'])
    
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('auth.logout'))
    
    
    # Verify user owns this account (additional security check)
    if user.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('auth.logout'))
    
    # Get last 6 transactions (only for this user - Requirement 14.4)
    recent_transactions = Transaction.query.filter_by(user_id=user.user_id)\
        .order_by(Transaction.timestamp.desc())\
        .limit(6)\
        .all()
    
    return render_template('dashboard.html',
                         user=user,
                         transactions=recent_transactions)


@customer_bp.route('/transactions')
@login_required
def transactions():
    """
    Display full transaction history for the customer.
    
    Shows all transactions ordered by timestamp (most recent first).
    
    Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 14.4
    """
    # Ensure user is a customer (Requirement 14.1)
    if session.get('role') != 'customer':
        flash('Access denied. Customers only.', 'danger')
        return redirect(url_for('admin.admin_dashboard'))
    
    # Get current user and validate ownership (Requirement 14.4)
    user = User.query.get(session['user_id'])
    
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('auth.logout'))
    
    # Verify user owns this account
    if user.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('auth.logout'))
    
    # Get all transactions for this user only (Requirement 14.4)
    all_transactions = Transaction.query.filter_by(user_id=user.user_id)\
        .order_by(Transaction.timestamp.desc())\
        .all()
    
    return render_template('transactions.html',
                         user=user,
                         transactions=all_transactions)


@customer_bp.route('/deposit', methods=['POST'])
@login_required
def deposit():
    """
    Process deposit transaction.
    
    Validates amount, updates balance, and creates transaction record.
    
    Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 14.4, 14.5
    """
    # Ensure user is a customer (Requirement 14.1)
    if session.get('role') != 'customer':
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        # Get amount from form and sanitize (Requirement 14.5)
        amount_str = sanitize_numeric(request.form.get('amount', ''), allow_negative=False, allow_decimal=True)
        
        if not amount_str:
            return jsonify({'error': 'Amount is required'}), 400
        
        # Convert to Decimal
        try:
            amount = Decimal(amount_str)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid amount format. Please enter a valid number.'}), 400
        
        # Validate amount is positive (Requirement 5.4)
        if amount <= 0:
            return jsonify({'error': 'Amount must be greater than zero'}), 400
        
        # Validate amount is reasonable (prevent overflow)
        if amount > Decimal('1000000'):
            return jsonify({'error': 'Deposit amount cannot exceed $1,000,000'}), 400
        
        # Validate decimal places
        if amount.as_tuple().exponent < -2:
            return jsonify({'error': 'Amount cannot have more than 2 decimal places'}), 400
        
        # Get current user and validate ownership (Requirement 14.4)
        user = User.query.get(session['user_id'])
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Verify user owns this account
        if user.user_id != session['user_id']:
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Update balance
        user.balance += amount
        new_balance = user.balance
        
        # Create transaction record
        transaction = Transaction(
            user_id=user.user_id,
            type='deposit',
            amount=amount,
            balance_after=new_balance,
            details='Deposit to account'
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Successfully deposited ${amount:.2f}',
            'new_balance': float(new_balance)
        }), 200
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': 'Transaction failed. Please try again.'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'An unexpected error occurred'}), 500


@customer_bp.route('/withdraw', methods=['POST'])
@login_required
def withdraw():
    """
    Process withdrawal transaction.
    
    Validates amount, checks sufficient balance, updates balance, and creates transaction record.
    
    Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 16.1, 14.4, 14.5
    """
    # Ensure user is a customer (Requirement 14.1)
    if session.get('role') != 'customer':
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        # Get amount from form and sanitize (Requirement 14.5)
        amount_str = sanitize_numeric(request.form.get('amount', ''), allow_negative=False, allow_decimal=True)
        
        if not amount_str:
            return jsonify({'error': 'Amount is required'}), 400
        
        # Convert to Decimal
        try:
            amount = Decimal(amount_str)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid amount format. Please enter a valid number.'}), 400
        
        # Validate amount is positive
        if amount <= 0:
            return jsonify({'error': 'Amount must be greater than zero'}), 400
        
        # Validate amount is reasonable
        if amount > Decimal('1000000'):
            return jsonify({'error': 'Withdrawal amount cannot exceed $1,000,000'}), 400
        
        # Validate decimal places
        if amount.as_tuple().exponent < -2:
            return jsonify({'error': 'Amount cannot have more than 2 decimal places'}), 400
        
        # Get current user and validate ownership (Requirement 14.4)
        user = User.query.get(session['user_id'])
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Verify user owns this account
        if user.user_id != session['user_id']:
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Check sufficient balance (Requirement 16.1)
        if user.balance < amount:
            return jsonify({'error': 'Insufficient balance'}), 400
        
        # Update balance
        user.balance -= amount
        new_balance = user.balance
        
        # Create transaction record
        transaction = Transaction(
            user_id=user.user_id,
            type='withdraw',
            amount=amount,
            balance_after=new_balance,
            details='Withdrawal from account'
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Successfully withdrew ${amount:.2f}',
            'new_balance': float(new_balance)
        }), 200
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': 'Transaction failed. Please try again.'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'An unexpected error occurred'}), 500


@customer_bp.route('/transfer', methods=['POST'])
@login_required
def transfer():
    """
    Process transfer transaction between accounts.
    
    Validates recipient account, checks sufficient balance, updates both balances,
    and creates dual transaction records.
    
    Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 16.2, 14.4, 14.5
    """
    # Ensure user is a customer (Requirement 14.1)
    if session.get('role') != 'customer':
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        # Get form data and sanitize (Requirement 14.5)
        recipient_account_str = sanitize_numeric(request.form.get('recipient_account', ''), allow_negative=False, allow_decimal=False)
        amount_str = sanitize_numeric(request.form.get('amount', ''), allow_negative=False, allow_decimal=True)
        
        if not recipient_account_str or not amount_str:
            return jsonify({'error': 'Recipient account and amount are required'}), 400
        
        # Convert recipient account to integer
        try:
            recipient_account = int(recipient_account_str)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid account number format'}), 400
        
        # Validate account number using utility function
        if not validate_account_number(recipient_account):
            return jsonify({'error': 'Account number must be 10 digits'}), 400
        
        # Convert amount to Decimal
        try:
            amount = Decimal(amount_str)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid amount format. Please enter a valid number.'}), 400
        
        # Validate amount is positive
        if amount <= 0:
            return jsonify({'error': 'Amount must be greater than zero'}), 400
        
        # Validate amount is reasonable
        if amount > Decimal('1000000'):
            return jsonify({'error': 'Transfer amount cannot exceed $1,000,000'}), 400
        
        # Validate decimal places
        if amount.as_tuple().exponent < -2:
            return jsonify({'error': 'Amount cannot have more than 2 decimal places'}), 400
        
        # Get current user (sender) and validate ownership (Requirement 14.4)
        sender = User.query.get(session['user_id'])
        
        if not sender:
            return jsonify({'error': 'User not found'}), 404
        
        # Verify user owns this account
        if sender.user_id != session['user_id']:
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Check if trying to transfer to own account
        if sender.account_number == recipient_account:
            return jsonify({'error': 'Cannot transfer to your own account'}), 400
        
        # Verify recipient account exists (Requirement 7.2, 16.2)
        recipient = User.query.filter_by(account_number=recipient_account).first()
        
        if not recipient:
            return jsonify({'error': 'Account not found'}), 404
        
        # Ensure recipient is a customer (not admin)
        if recipient.role != 'customer':
            return jsonify({'error': 'Cannot transfer to this account'}), 400
        
        # Check sufficient balance (Requirement 7.3)
        if sender.balance < amount:
            return jsonify({'error': 'Insufficient balance'}), 400
        
        # Perform transfer (atomic transaction)
        # Deduct from sender
        sender.balance -= amount
        sender_new_balance = sender.balance
        
        # Add to recipient
        recipient.balance += amount
        recipient_new_balance = recipient.balance
        
        # Create transaction record for sender (negative/outgoing)
        sender_transaction = Transaction(
            user_id=sender.user_id,
            type='transfer',
            amount=-amount,  # Negative to indicate outgoing
            balance_after=sender_new_balance,
            details=f'Transfer to account {recipient_account}'
        )
        
        # Create transaction record for recipient (positive/incoming)
        recipient_transaction = Transaction(
            user_id=recipient.user_id,
            type='transfer',
            amount=amount,  # Positive to indicate incoming
            balance_after=recipient_new_balance,
            details=f'Transfer from account {sender.account_number}'
        )
        
        db.session.add(sender_transaction)
        db.session.add(recipient_transaction)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Successfully transferred ${amount:.2f} to account {recipient_account}',
            'new_balance': float(sender_new_balance)
        }), 200
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': 'Transaction failed. Please try again.'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'An unexpected error occurred'}), 500


@customer_bp.route('/chart-data')
@login_required
def chart_data():
    """
    Return JSON data for customer transaction chart.
    
    Returns last 6 transactions formatted for Chart.js line chart.
    
    Requirements: 13.1, 13.3, 13.4, 14.4
    """
    # Ensure user is a customer (Requirement 14.1)
    if session.get('role') != 'customer':
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        # Get current user and validate ownership (Requirement 14.4)
        user = User.query.get(session['user_id'])
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Verify user owns this account
        if user.user_id != session['user_id']:
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get last 6 transactions (only for this user - Requirement 14.4)
        transactions = Transaction.query.filter_by(user_id=user.user_id)\
            .order_by(Transaction.timestamp.asc())\
            .limit(6)\
            .all()
        
        # Format data for Chart.js
        labels = []
        data = []
        
        for transaction in transactions:
            # Format timestamp
            labels.append(transaction.timestamp.strftime('%m/%d %H:%M'))
            # Use absolute value of amount for chart
            data.append(float(abs(transaction.amount)))
        
        return jsonify({
            'labels': labels,
            'data': data
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to load chart data'}), 500
