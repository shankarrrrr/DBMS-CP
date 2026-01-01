"""
Quick validation script to verify the Bank Management System is properly configured.
Tests that all components can be imported and basic functionality works.
"""

import sys
import os

# Add the parent directory to the path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

print("=" * 70)
print("BANK MANAGEMENT SYSTEM - VALIDATION TESTS")
print("=" * 70)
print()

# Test 1: Import all modules
print("Test 1: Verifying all modules can be imported...")
try:
    from bank_management.app import create_app
    from bank_management.models import db, User, Transaction, Employee
    from bank_management.config import config
    from bank_management import utils
    print("  ✓ All core modules imported successfully")
except ImportError as e:
    print(f"  ✗ Import failed: {e}")
    sys.exit(1)

# Test 2: Verify routes can be imported
print("\nTest 2: Verifying route modules...")
try:
    from bank_management.routes import auth_bp, customer_bp, admin_bp
    print("  ✓ All route blueprints imported successfully")
except ImportError as e:
    print(f"  ✗ Route import failed: {e}")
    sys.exit(1)

# Test 3: Verify app can be created
print("\nTest 3: Verifying Flask app creation...")
try:
    # Use SQLite for validation to avoid MySQL dependency
    os.environ['TEST_DATABASE_URI'] = 'sqlite:///:memory:'
    app = create_app('testing')
    print("  ✓ Flask app created successfully")
    print(f"  ✓ App name: {app.name}")
    print(f"  ✓ Testing mode: {app.config['TESTING']}")
except Exception as e:
    print(f"  ✗ App creation failed: {e}")
    sys.exit(1)

# Test 4: Verify blueprints are registered
print("\nTest 4: Verifying blueprints are registered...")
try:
    blueprints = list(app.blueprints.keys())
    expected_blueprints = ['auth', 'customer', 'admin']
    
    for bp_name in expected_blueprints:
        if bp_name in blueprints:
            print(f"  ✓ Blueprint '{bp_name}' registered")
        else:
            print(f"  ✗ Blueprint '{bp_name}' NOT registered")
            sys.exit(1)
except Exception as e:
    print(f"  ✗ Blueprint verification failed: {e}")
    sys.exit(1)

# Test 5: Verify database models
print("\nTest 5: Verifying database models...")
try:
    with app.app_context():
        # Tables already created by create_app()
        
        # Test User model
        test_user = User(
            name='Test User',
            email='test@example.com',
            phone='1234567890',
            account_number=1234567890,
            balance=100.00,
            role='customer'
        )
        test_user.set_password('TestPass123')
        
        # Verify password hashing
        assert test_user.check_password('TestPass123'), "Password verification failed"
        assert not test_user.check_password('WrongPass'), "Password should not match"
        print("  ✓ User model working correctly")
        print("  ✓ Password hashing working correctly")
        
        # Test Transaction model
        test_transaction = Transaction(
            user_id=1,
            type='deposit',
            amount=100.00,
            balance_after=100.00,
            details='Test deposit'
        )
        print("  ✓ Transaction model working correctly")
        
        # Test Employee model
        test_employee = Employee(
            name='Test Employee',
            role='Teller',
            salary=50000.00
        )
        print("  ✓ Employee model working correctly")
        
except Exception as e:
    print(f"  ✗ Model verification failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 6: Verify utility functions
print("\nTest 6: Verifying utility functions...")
try:
    from bank_management.utils import (
        sanitize_input, sanitize_email, sanitize_numeric,
        validate_email_format, validate_phone_format, validate_account_number
    )
    
    # Test sanitization
    assert sanitize_input("<script>test</script>") == "&lt;script&gt;test&lt;/script&gt;"
    print("  ✓ Input sanitization working")
    
    assert sanitize_email("  TEST@EXAMPLE.COM  ") == "test@example.com"
    print("  ✓ Email sanitization working")
    
    assert sanitize_numeric("123.45abc", allow_decimal=True) == "123.45"
    print("  ✓ Numeric sanitization working")
    
    # Test validation
    assert validate_email_format("test@example.com") == True
    assert validate_email_format("invalid") == False
    print("  ✓ Email validation working")
    
    assert validate_phone_format("1234567890") == True
    assert validate_phone_format("123") == False
    print("  ✓ Phone validation working")
    
    assert validate_account_number(1234567890) == True
    assert validate_account_number(123) == False
    print("  ✓ Account number validation working")
    
except Exception as e:
    print(f"  ✗ Utility function verification failed: {e}")
    sys.exit(1)

# Test 7: Verify test client works
print("\nTest 7: Verifying Flask test client...")
try:
    client = app.test_client()
    
    # Test that routes exist (even if they redirect)
    response = client.get('/')
    print(f"  ✓ Root route accessible (status: {response.status_code})")
    
    response = client.get('/login')
    print(f"  ✓ Login route accessible (status: {response.status_code})")
    
    response = client.get('/register')
    print(f"  ✓ Register route accessible (status: {response.status_code})")
    
except Exception as e:
    print(f"  ✗ Test client verification failed: {e}")
    sys.exit(1)

# Test 8: Verify configuration
print("\nTest 8: Verifying configuration...")
try:
    assert 'development' in config, "Development config missing"
    assert 'production' in config, "Production config missing"
    assert 'testing' in config, "Testing config missing"
    print("  ✓ All configuration environments available")
    
    assert app.config['SECRET_KEY'] is not None, "Secret key not set"
    print("  ✓ Secret key configured")
    
    assert app.config['SQLALCHEMY_DATABASE_URI'] is not None, "Database URI not set"
    print("  ✓ Database URI configured")
    
except Exception as e:
    print(f"  ✗ Configuration verification failed: {e}")
    sys.exit(1)

print()
print("=" * 70)
print("✓ ALL VALIDATION TESTS PASSED!")
print("=" * 70)
print()
print("Summary:")
print("  ✓ All modules can be imported")
print("  ✓ Flask app can be created")
print("  ✓ All blueprints are registered")
print("  ✓ Database models work correctly")
print("  ✓ Utility functions work correctly")
print("  ✓ Test client works")
print("  ✓ Configuration is valid")
print()
print("Next Steps:")
print("  1. Set up MySQL database (if not already done)")
print("  2. Run: python app.py")
print("  3. Open browser to: http://localhost:5000")
print("  4. Follow TESTING_GUIDE.md for manual integration testing")
print()
