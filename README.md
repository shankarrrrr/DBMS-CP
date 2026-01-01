# Bank Management System

A comprehensive web-based banking application built with Flask, MySQL, and modern web technologies.

## Features

### Customer Features
- 🔐 Secure user registration and authentication
- 💰 Account balance management
- 💵 Deposit funds
- 💸 Withdraw funds
- 🔄 Transfer money between accounts
- 📊 Transaction history with visualizations
- 📈 Interactive charts showing transaction trends

### Admin Features
- 👥 View all customers and their accounts
- 📋 View all system transactions
- 👔 Manage employees (add, view, delete)
- 📊 Dashboard with statistics and charts
- 📈 Employee salary visualization

### Security Features
- 🔒 Password hashing with Werkzeug (bcrypt)
- 🛡️ Input sanitization and XSS prevention
- 🔐 SQL injection prevention with SQLAlchemy ORM
- 🍪 Secure session management
- 🔑 CSRF protection
- 🛡️ Security headers (CSP, X-Frame-Options, etc.)

## Technology Stack

- **Backend**: Flask 2.3.3
- **Database**: MySQL 8.0 with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, JavaScript
- **Charts**: Chart.js
- **Security**: Werkzeug password hashing
- **Testing**: Python unittest framework

## Quick Start

### Prerequisites
- Python 3.8+
- MySQL 8.0+
- pip (Python package manager)

### MySQL Credentials
- **User**: appuser
- **Password**: app123
- **Database**: bank_db

### Installation

**Quick Start (Recommended)**
```powershell
cd bank_management
.\quick_start.bat
```

**Or Manual Setup:**

1. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   pip install cryptography
   ```

2. **Setup database**
   ```powershell
   cd bank_management
   .\setup_database.bat
   ```

3. **Run the application**
   ```powershell
   python app.py
   ```

4. **Access the application**
   Open your browser to: `http://localhost:5000`

**See START_HERE.md for detailed instructions and troubleshooting.**

## Default Credentials

### Admin Account
- Email: `admin@bank.com`
- Password: `Admin123`

### Sample Customer
- Email: `john.doe@example.com`
- Password: `Password123`
- Account: 1234567890

## Testing

### Automated Tests

```powershell
# Run all tests
python test_security.py      # Security features
python test_validation.py    # System validation
python test_integration.py   # Integration tests
```

### Manual Testing

Follow the comprehensive testing guide:
```powershell
# Open TESTING_GUIDE.md for detailed test procedures
```

## Project Structure

```
bank_management/
├── app.py                      # Application entry point
├── config.py                   # Configuration settings
├── models.py                   # Database models
├── utils.py                    # Utility functions
├── schema.sql                  # Database schema
├── requirements.txt            # Dependencies
│
├── routes/                     # Application routes
│   ├── __init__.py
│   ├── auth.py                # Authentication
│   ├── customer.py            # Customer operations
│   └── admin.py               # Admin operations
│
├── templates/                  # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── customer_dashboard.html
│   ├── admin_dashboard.html
│   └── ...
│
├── static/                     # Static files
│   ├── css/
│   ├── js/
│   └── images/
│
├── tests/                      # Test files
│   ├── test_security.py
│   ├── test_validation.py
│   └── test_integration.py
│
└── docs/                       # Documentation
    ├── SETUP_INSTRUCTIONS.md
    ├── TESTING_GUIDE.md
    └── TEST_RESULTS.md
```

## Configuration

### Database Configuration

Edit `config.py` or set environment variables:

```python
# Development
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://appuser:app123@localhost/bank_db'

# Production
SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URI')
```

### Security Configuration

```python
# Change in production!
SECRET_KEY = 'your-secret-key-here'
SESSION_COOKIE_SECURE = True  # Enable for HTTPS
```

## API Endpoints

### Authentication
- `GET /` - Home page
- `GET /login` - Login page
- `POST /login` - Process login
- `GET /register` - Registration page
- `POST /register` - Process registration
- `GET /logout` - Logout

### Customer Routes
- `GET /dashboard` - Customer dashboard
- `POST /deposit` - Deposit funds
- `POST /withdraw` - Withdraw funds
- `POST /transfer` - Transfer funds
- `GET /transactions` - Transaction history
- `GET /chart-data` - Chart data (JSON)

### Admin Routes
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/customers` - View all customers
- `GET /admin/transactions` - View all transactions
- `GET /admin/employees` - View employees
- `POST /admin/employees` - Add employee
- `POST /admin/employees/delete/<id>` - Delete employee
- `GET /admin/chart-data` - Chart data (JSON)

## Database Schema

### Users Table
- user_id (PK)
- name
- email (unique)
- phone
- password (hashed)
- account_number (unique)
- balance
- role (customer/admin)
- created_at

### Transactions Table
- transaction_id (PK)
- user_id (FK)
- type (deposit/withdraw/transfer)
- amount
- timestamp
- balance_after
- details

### Employees Table
- emp_id (PK)
- name
- role
- salary

## Security Best Practices

✓ Passwords are hashed using Werkzeug (bcrypt)  
✓ Input sanitization prevents XSS attacks  
✓ SQLAlchemy ORM prevents SQL injection  
✓ CSRF protection enabled  
✓ Secure session cookies (HttpOnly, SameSite)  
✓ Security headers configured  
✓ Input validation on all forms  
✓ Role-based access control  

## Testing Coverage

- ✓ User registration and login
- ✓ Customer operations (deposit, withdraw, transfer)
- ✓ Admin operations (customers, employees, transactions)
- ✓ Error handling and validation
- ✓ Security features
- ✓ Session management
- ✓ Responsive design

See `TEST_RESULTS.md` for detailed test results.

## Troubleshooting

### Common Issues

**MySQL Connection Error**
```powershell
# Check MySQL service
Get-Service -Name MySQL*

# Start MySQL
Start-Service -Name "MySQL80"
```

**Port Already in Use**
```python
# Change port in app.py
app.run(port=5001)
```

**Module Not Found**
```powershell
pip install -r requirements.txt
pip install cryptography
```

See `SETUP_INSTRUCTIONS.md` for more troubleshooting tips.

## Documentation

- **SETUP_INSTRUCTIONS.md** - Detailed setup guide
- **TESTING_GUIDE.md** - Comprehensive testing procedures
- **TEST_RESULTS.md** - Test execution results
- **requirements.md** - System requirements specification
- **design.md** - System design document

## Development

### Running in Development Mode

```powershell
# Set environment
$env:FLASK_ENV = "development"

# Run with debug mode
python app.py
```

### Running Tests

```powershell
# Run specific test
python test_security.py

# Run all tests
python test_security.py && python test_validation.py && python test_integration.py
```

## Production Deployment

### Pre-deployment Checklist

- [ ] Update SECRET_KEY
- [ ] Set SESSION_COOKIE_SECURE = True
- [ ] Configure production database
- [ ] Set DEBUG = False
- [ ] Configure logging
- [ ] Set up SSL/TLS
- [ ] Configure reverse proxy
- [ ] Set up monitoring

### Deployment Steps

1. Set up production server
2. Install dependencies
3. Configure database
4. Set environment variables
5. Use production WSGI server (gunicorn)
6. Configure nginx/Apache reverse proxy
7. Set up SSL certificates
8. Configure firewall
9. Set up backups
10. Enable monitoring

## Contributing

This project was developed as part of a database management system course project.

## License

This project is for educational purposes.

## Support

For issues or questions:
1. Check SETUP_INSTRUCTIONS.md
2. Review TESTING_GUIDE.md
3. Check TEST_RESULTS.md
4. Review troubleshooting section

---

**Status**: ✓ Fully Tested and Ready for Deployment

**Version**: 1.0.0

**Last Updated**: November 10, 2025
