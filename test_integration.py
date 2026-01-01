"""
Integration and End-to-End Testing for Bank Management System.
Tests complete user flows, all operations, and system integration.
"""

import sys
import os

# Add the parent directory to the path to import app modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from bank_management.app import create_app
from bank_management.models import db, User, Transaction, Employee
from decimal import Decimal
import json


class TestRunner:
    """Test runner for integration tests."""
    
    def __init__(self):
        """Initialize test runner with Flask test client."""
        # Override config to use SQLite for testing
        os.environ['DATABASE_URI'] = 'sqlite:///:memory:'
        self.app = create_app('testing')
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        # Test data
        self.test_customer_email = 'testcustomer@example.com'
        self.test_customer_password = 'TestPass123'
        self.test_admin_email = 'admin@bank.com'
        self.test_admin_password = 'Admin123'
        
        self.test_customer_id = None
        self.test_customer_account = None
        self.test_recipient_account = None
    
    def setup_database(self):
        """Set up test database with fresh tables."""
        print("Setting up test database...")
        with self.app.app_context():
            db.drop_all()
            db.create_all()
        
            # Create admin user
            admin = User(
                name='Admin User',
                email=self.test_admin_email,
                phone='1234567890',
                account_number=User.generate_account_number(),
                balance=Decimal('0.00'),
                role='admin'
            )
            admin.set_password(self.test_admin_password)
            db.session.add(admin)
            
            # Create a recipient customer for transfer tests
            recipient = User(
                name='Recipient User',
                email='recipient@example.com',
                phone='9876543210',
                account_number=User.generate_account_number(),
                balance=Decimal('1000.00'),
                role='customer'
            )
            recipient.set_password('RecipientPass123')
            db.session.add(recipient)
            
            # Create sample employees
            employees = [
                Employee(name='John Doe', role='Manager', salary=Decimal('75000.00')),
                Employee(name='Jane Smith', role='Teller', salary=Decimal('45000.00')),
                Employee(name='Bob Johnson', role='Accountant', salary=Decimal('60000.00'))
            ]
            for emp in employees:
                db.session.add(emp)
            
            db.session.commit()
            
            # Store recipient account for transfer tests
            self.test_recipient_account = recipient.account_number
            
            print("✓ Test database setup complete\n")
    
    def teardown_database(self):
        """Clean up test database."""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
        self.app_context.pop()
    
    def test_user_registration_and_login_flow(self):
        """Test complete user registration and login flow."""
        print("Testing user registration and login flow...")
        
        # Test registration page loads
        response = self.client.get('/register')
        assert response.status_code == 200, "Registration page should load"
        assert b'Register' in response.data, "Registration page should contain 'Register'"
        print("  ✓ Registration page loads correctly")
        
        # Test successful registration
        response = self.client.post('/register', data={
            'name': 'Test Customer',
            'email': self.test_customer_email,
            'phone': '5551234567',
            'password': self.test_customer_password,
            'initial_deposit': '500.00'
        }, follow_redirects=True)
        assert response.status_code == 200, "Registration should succeed"
        assert b'Login' in response.data, "Should redirect to login page"
        print("  ✓ User registration successful")
        
        # Verify user was created in database
        user = User.query.filter_by(email=self.test_customer_email).first()
        assert user is not None, "User should exist in database"
        assert user.name == 'Test Customer', "User name should match"
        assert user.balance == Decimal('500.00'), "Initial balance should be set"
        assert user.role == 'customer', "User role should be customer"
        assert user.account_number is not None, "Account number should be generated"
        self.test_customer_id = user.user_id
        self.test_customer_account = user.account_number
        print("  ✓ User data correctly stored in database")
        
        # Test duplicate email registration
        response = self.client.post('/register', data={
            'name': 'Another User',
            'email': self.test_customer_email,
            'phone': '5559999999',
            'password': 'AnotherPass123',
            'initial_deposit': '100.00'
        }, follow_redirects=True)
        assert b'already registered' in response.data or b'already exists' in response.data, \
            "Should show error for duplicate email"
        print("  ✓ Duplicate email registration prevented")
        
        # Test login page loads
        response = self.client.get('/login')
        assert response.status_code == 200, "Login page should load"
        assert b'Login' in response.data, "Login page should contain 'Login'"
        print("  ✓ Login page loads correctly")
        
        # Test successful login
        response = self.client.post('/login', data={
            'email': self.test_customer_email,
            'password': self.test_customer_password
        }, follow_redirects=True)
        assert response.status_code == 200, "Login should succeed"
        assert b'Dashboard' in response.data or b'dashboard' in response.data, \
            "Should redirect to dashboard"
        print("  ✓ Customer login successful")
        
        # Test invalid login credentials
        self.client.get('/logout', follow_redirects=True)  # Logout first
        response = self.client.post('/login', data={
            'email': self.test_customer_email,
            'password': 'WrongPassword'
        }, follow_redirects=True)
        assert b'Invalid' in response.data or b'incorrect' in response.data, \
            "Should show error for invalid credentials"
        print("  ✓ Invalid login credentials rejected")
        
        print("✓ User registration and login flow tests passed!\n")
    
    def test_customer_operations(self):
        """Test all customer operations (deposit, withdraw, transfer)."""
        print("Testing customer operations...")
        
        # Login as customer
        self.client.post('/login', data={
            'email': self.test_customer_email,
            'password': self.test_customer_password
        }, follow_redirects=True)
        
        # Test dashboard access
        response = self.client.get('/dashboard')
        assert response.status_code == 200, "Dashboard should be accessible"
        assert b'Account Number' in response.data or b'account' in response.data, \
            "Dashboard should show account info"
        print("  ✓ Customer dashboard accessible")
        
        # Test deposit operation
        initial_balance = User.query.get(self.test_customer_id).balance
        response = self.client.post('/deposit', data={
            'amount': '250.00'
        }, follow_redirects=True)
        assert response.status_code == 200, "Deposit should succeed"
        
        user = User.query.get(self.test_customer_id)
        expected_balance = initial_balance + Decimal('250.00')
        assert user.balance == expected_balance, \
            f"Balance should be {expected_balance}, got {user.balance}"
        
        # Verify transaction was recorded
        transaction = Transaction.query.filter_by(
            user_id=self.test_customer_id,
            type='deposit'
        ).first()
        assert transaction is not None, "Deposit transaction should be recorded"
        assert transaction.amount == Decimal('250.00'), "Transaction amount should match"
        print("  ✓ Deposit operation successful")
        
        # Test invalid deposit (negative amount)
        response = self.client.post('/deposit', data={
            'amount': '-50.00'
        })
        assert response.status_code != 200 or b'error' in response.data.lower(), \
            "Negative deposit should be rejected"
        print("  ✓ Invalid deposit rejected")
        
        # Test withdraw operation
        current_balance = User.query.get(self.test_customer_id).balance
        response = self.client.post('/withdraw', data={
            'amount': '100.00'
        }, follow_redirects=True)
        assert response.status_code == 200, "Withdraw should succeed"
        
        user = User.query.get(self.test_customer_id)
        expected_balance = current_balance - Decimal('100.00')
        assert user.balance == expected_balance, \
            f"Balance should be {expected_balance}, got {user.balance}"
        
        # Verify transaction was recorded
        transaction = Transaction.query.filter_by(
            user_id=self.test_customer_id,
            type='withdraw'
        ).first()
        assert transaction is not None, "Withdraw transaction should be recorded"
        print("  ✓ Withdraw operation successful")
        
        # Test insufficient balance withdrawal
        current_balance = User.query.get(self.test_customer_id).balance
        response = self.client.post('/withdraw', data={
            'amount': str(float(current_balance) + 1000.00)
        })
        response_data = response.data.decode() if isinstance(response.data, bytes) else response.data
        assert 'insufficient' in response_data.lower() or response.status_code == 400, \
            "Insufficient balance withdrawal should be rejected"
        print("  ✓ Insufficient balance withdrawal rejected")
        
        # Test transfer operation
        current_balance = User.query.get(self.test_customer_id).balance
        recipient_balance = User.query.filter_by(
            account_number=self.test_recipient_account
        ).first().balance
        
        response = self.client.post('/transfer', data={
            'recipient_account': str(self.test_recipient_account),
            'amount': '50.00'
        }, follow_redirects=True)
        assert response.status_code == 200, "Transfer should succeed"
        
        # Verify sender balance
        user = User.query.get(self.test_customer_id)
        expected_sender_balance = current_balance - Decimal('50.00')
        assert user.balance == expected_sender_balance, \
            f"Sender balance should be {expected_sender_balance}, got {user.balance}"
        
        # Verify recipient balance
        recipient = User.query.filter_by(account_number=self.test_recipient_account).first()
        expected_recipient_balance = recipient_balance + Decimal('50.00')
        assert recipient.balance == expected_recipient_balance, \
            f"Recipient balance should be {expected_recipient_balance}, got {recipient.balance}"
        
        # Verify both transactions were recorded
        sender_transaction = Transaction.query.filter_by(
            user_id=self.test_customer_id,
            type='transfer'
        ).first()
        assert sender_transaction is not None, "Sender transfer transaction should be recorded"
        print("  ✓ Transfer operation successful")
        
        # Test transfer to invalid account
        response = self.client.post('/transfer', data={
            'recipient_account': '9999999999',
            'amount': '10.00'
        })
        response_data = response.data.decode() if isinstance(response.data, bytes) else response.data
        assert 'not found' in response_data.lower() or response.status_code == 404, \
            "Transfer to invalid account should be rejected"
        print("  ✓ Transfer to invalid account rejected")
        
        # Test transaction history
        response = self.client.get('/transactions')
        assert response.status_code == 200, "Transaction history should be accessible"
        assert b'Transaction' in response.data or b'transaction' in response.data, \
            "Transaction history should show transactions"
        print("  ✓ Transaction history accessible")
        
        print("✓ Customer operations tests passed!\n")
    
    def test_admin_operations(self):
        """Test admin operations (view customers, manage employees, view transactions)."""
        print("Testing admin operations...")
        
        # Logout customer and login as admin
        self.client.get('/logout', follow_redirects=True)
        self.client.post('/login', data={
            'email': self.test_admin_email,
            'password': self.test_admin_password
        }, follow_redirects=True)
        
        # Test admin dashboard access
        response = self.client.get('/admin/dashboard')
        assert response.status_code == 200, "Admin dashboard should be accessible"
        assert b'Admin' in response.data or b'admin' in response.data, \
            "Admin dashboard should show admin content"
        print("  ✓ Admin dashboard accessible")
        
        # Test view all customers
        response = self.client.get('/admin/customers')
        assert response.status_code == 200, "Customers page should be accessible"
        assert self.test_customer_email.encode() in response.data, \
            "Should show registered customers"
        print("  ✓ View all customers successful")
        
        # Test view all transactions
        response = self.client.get('/admin/transactions')
        assert response.status_code == 200, "Transactions page should be accessible"
        assert b'Transaction' in response.data or b'transaction' in response.data, \
            "Should show transactions"
        print("  ✓ View all transactions successful")
        
        # Test view employees
        response = self.client.get('/admin/employees')
        assert response.status_code == 200, "Employees page should be accessible"
        assert b'John Doe' in response.data or b'Employee' in response.data, \
            "Should show employees"
        print("  ✓ View employees successful")
        
        # Test add employee
        initial_count = Employee.query.count()
        response = self.client.post('/admin/employees', data={
            'name': 'New Employee',
            'role': 'Clerk',
            'salary': '40000.00'
        }, follow_redirects=True)
        assert response.status_code == 200, "Add employee should succeed"
        
        new_count = Employee.query.count()
        assert new_count == initial_count + 1, "Employee count should increase"
        
        new_employee = Employee.query.filter_by(name='New Employee').first()
        assert new_employee is not None, "New employee should exist"
        assert new_employee.role == 'Clerk', "Employee role should match"
        print("  ✓ Add employee successful")
        
        # Test delete employee
        employee_to_delete = Employee.query.filter_by(name='New Employee').first()
        response = self.client.post(f'/admin/employees/delete/{employee_to_delete.emp_id}',
                                    follow_redirects=True)
        assert response.status_code == 200, "Delete employee should succeed"
        
        deleted_employee = Employee.query.get(employee_to_delete.emp_id)
        assert deleted_employee is None, "Employee should be deleted"
        print("  ✓ Delete employee successful")
        
        print("✓ Admin operations tests passed!\n")
    
    def test_chart_data_endpoints(self):
        """Test that chart data endpoints return correct JSON data."""
        print("Testing chart data endpoints...")
        
        # Login as customer
        self.client.get('/logout', follow_redirects=True)
        self.client.post('/login', data={
            'email': self.test_customer_email,
            'password': self.test_customer_password
        }, follow_redirects=True)
        
        # Test customer chart data
        response = self.client.get('/chart-data')
        assert response.status_code == 200, "Chart data endpoint should be accessible"
        assert response.content_type == 'application/json', "Should return JSON"
        
        data = json.loads(response.data)
        assert 'labels' in data, "Chart data should have labels"
        assert 'data' in data, "Chart data should have data"
        assert isinstance(data['labels'], list), "Labels should be a list"
        assert isinstance(data['data'], list), "Data should be a list"
        print("  ✓ Customer chart data endpoint working")
        
        # Login as admin
        self.client.get('/logout', follow_redirects=True)
        self.client.post('/login', data={
            'email': self.test_admin_email,
            'password': self.test_admin_password
        }, follow_redirects=True)
        
        # Test admin chart data
        response = self.client.get('/admin/chart-data')
        assert response.status_code == 200, "Admin chart data endpoint should be accessible"
        assert response.content_type == 'application/json', "Should return JSON"
        
        data = json.loads(response.data)
        assert 'labels' in data, "Chart data should have labels"
        assert 'data' in data, "Chart data should have data"
        assert len(data['labels']) > 0, "Should have employee data"
        print("  ✓ Admin chart data endpoint working")
        
        print("✓ Chart data endpoints tests passed!\n")
    
    def test_error_handling(self):
        """Test error handling for various scenarios."""
        print("Testing error handling...")
        
        # Test 404 error
        response = self.client.get('/nonexistent-page')
        assert response.status_code == 404, "Should return 404 for nonexistent page"
        assert b'404' in response.data or b'not found' in response.data.lower(), \
            "Should show 404 error message"
        print("  ✓ 404 error handling working")
        
        # Test unauthorized access (customer trying to access admin page)
        self.client.get('/logout', follow_redirects=True)
        self.client.post('/login', data={
            'email': self.test_customer_email,
            'password': self.test_customer_password
        }, follow_redirects=True)
        
        response = self.client.get('/admin/dashboard')
        assert response.status_code == 401 or response.status_code == 403, \
            "Should return 401/403 for unauthorized access"
        print("  ✓ Unauthorized access prevented")
        
        # Test accessing protected route without login
        self.client.get('/logout', follow_redirects=True)
        response = self.client.get('/dashboard', follow_redirects=True)
        assert b'Login' in response.data or b'login' in response.data, \
            "Should redirect to login page"
        print("  ✓ Protected route access without login prevented")
        
        print("✓ Error handling tests passed!\n")
    
    def test_session_management(self):
        """Test session management and logout functionality."""
        print("Testing session management...")
        
        # Test login creates session
        response = self.client.post('/login', data={
            'email': self.test_customer_email,
            'password': self.test_customer_password
        }, follow_redirects=True)
        assert response.status_code == 200, "Login should succeed"
        
        # Test session persists across requests
        response = self.client.get('/dashboard')
        assert response.status_code == 200, "Should access dashboard with active session"
        print("  ✓ Session persists across requests")
        
        # Test logout clears session
        response = self.client.get('/logout', follow_redirects=True)
        assert response.status_code == 200, "Logout should succeed"
        assert b'Login' in response.data or b'login' in response.data, \
            "Should redirect to login page"
        
        # Test cannot access protected route after logout
        response = self.client.get('/dashboard', follow_redirects=True)
        assert b'Login' in response.data or b'login' in response.data, \
            "Should redirect to login page after logout"
        print("  ✓ Logout clears session correctly")
        
        print("✓ Session management tests passed!\n")
    
    def run_all_tests(self):
        """Run all integration tests."""
        print("=" * 70)
        print("BANK MANAGEMENT SYSTEM - INTEGRATION TESTS")
        print("=" * 70)
        print()
        
        try:
            self.setup_database()
            
            # Run all test suites
            self.test_user_registration_and_login_flow()
            self.test_customer_operations()
            self.test_admin_operations()
            self.test_chart_data_endpoints()
            self.test_error_handling()
            self.test_session_management()
            
            print("=" * 70)
            print("✓ ALL INTEGRATION TESTS PASSED!")
            print("=" * 70)
            print()
            print("Test Summary:")
            print("  ✓ User registration and login flow")
            print("  ✓ Customer operations (deposit, withdraw, transfer)")
            print("  ✓ Admin operations (customers, employees, transactions)")
            print("  ✓ Chart data endpoints")
            print("  ✓ Error handling")
            print("  ✓ Session management")
            print()
            
            return True
            
        except AssertionError as e:
            print()
            print("=" * 70)
            print("✗ TEST FAILED")
            print("=" * 70)
            print(f"Error: {e}")
            print()
            return False
            
        except Exception as e:
            print()
            print("=" * 70)
            print("✗ ERROR DURING TESTING")
            print("=" * 70)
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            print()
            return False
            
        finally:
            self.teardown_database()


if __name__ == '__main__':
    runner = TestRunner()
    success = runner.run_all_tests()
    sys.exit(0 if success else 1)
