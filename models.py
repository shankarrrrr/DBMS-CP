"""
Database models for the Bank Management System.
"""

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import random

db = SQLAlchemy()


class User(db.Model):
    """User model for customers and admins."""
    
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(15), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    account_number = db.Column(db.BigInteger, unique=True, nullable=False, index=True)
    balance = db.Column(db.Numeric(10, 2), default=0.00)
    role = db.Column(db.Enum('customer', 'admin', name='user_roles'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with transactions
    transactions = db.relationship('Transaction', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """
        Hash and store the password.
        
        Args:
            password (str): Plain text password to hash
        """
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        """
        Verify the password against the stored hash.
        
        Args:
            password (str): Plain text password to verify
            
        Returns:
            bool: True if password matches, False otherwise
        """
        return check_password_hash(self.password, password)
    
    @staticmethod
    def generate_account_number():
        """
        Generate a unique 10-digit account number.
        
        Returns:
            int: Unique 10-digit account number
        """
        while True:
            account_num = random.randint(1000000000, 9999999999)
            # Check if account number already exists
            if not User.query.filter_by(account_number=account_num).first():
                return account_num
    
    def __repr__(self):
        return f'<User {self.name} ({self.email})>'


class Transaction(db.Model):
    """Transaction model for banking operations."""
    
    __tablename__ = 'transactions'
    
    transaction_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    type = db.Column(db.Enum('deposit', 'withdraw', 'transfer', name='transaction_types'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    balance_after = db.Column(db.Numeric(10, 2), nullable=False)
    details = db.Column(db.String(255))
    
    def __repr__(self):
        return f'<Transaction {self.transaction_id}: {self.type} ${self.amount}>'


class Employee(db.Model):
    """Employee model for bank staff management."""
    
    __tablename__ = 'employees'
    
    emp_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.Numeric(10, 2), nullable=False)
    
    def __repr__(self):
        return f'<Employee {self.name} - {self.role}>'
