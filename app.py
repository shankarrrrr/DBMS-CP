"""
Bank Management System - Main Application Entry Point
"""

from flask import Flask, render_template
from models import db
from config import config
import os
import html
import re


def create_app(config_name=None):
    """
    Application factory function to create and configure the Flask app.
    
    Args:
        config_name (str): Configuration environment name ('development', 'production', 'testing')
        
    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app.config.from_object(config.get(config_name, config['default']))
    
    # Initialize SQLAlchemy with the app
    db.init_app(app)
    
    # Register security headers
    register_security_headers(app)
    
    # Register blueprints
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register template filters
    register_template_filters(app)
    
    # Create database tables if they don't exist
    with app.app_context():
        db.create_all()
    
    return app


def register_security_headers(app):
    """
    Register security headers middleware.
    
    Args:
        app (Flask): Flask application instance
    """
    @app.after_request
    def set_security_headers(response):
        """Add security headers to all responses."""
        # Prevent clickjacking
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        
        # Prevent MIME type sniffing
        response.headers['X-Content-Type-Options'] = 'nosniff'
        
        # Enable XSS protection
        response.headers['X-XSS-Protection'] = '1; mode=block'
        
        # Content Security Policy
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "img-src 'self' data:; "
            "font-src 'self' https://cdn.jsdelivr.net;"
        )
        
        # Referrer policy
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        return response


def register_blueprints(app):
    """
    Register all Flask blueprints with the application.
    
    Args:
        app (Flask): Flask application instance
    """
    from routes import auth_bp, customer_bp, admin_bp
    
    # Register authentication blueprint
    app.register_blueprint(auth_bp, url_prefix='/')
    
    # Register customer blueprint
    app.register_blueprint(customer_bp, url_prefix='/')
    
    # Register admin blueprint
    app.register_blueprint(admin_bp, url_prefix='/admin')


def register_error_handlers(app):
    """
    Register custom error handlers for the application.
    
    Args:
        app (Flask): Flask application instance
    """
    
    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 Not Found errors."""
        return render_template('error.html',
                             error_code=404,
                             message='Page not found'), 404
    
    @app.errorhandler(401)
    def unauthorized_error(error):
        """Handle 401 Unauthorized errors."""
        return render_template('error.html',
                             error_code=401,
                             message='Unauthorized access'), 401
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server errors."""
        db.session.rollback()  # Rollback any failed database transactions
        return render_template('error.html',
                             error_code=500,
                             message='Internal server error'), 500


def register_template_filters(app):
    """
    Register custom template filters for security and formatting.
    
    Args:
        app (Flask): Flask application instance
    """
    @app.template_filter('sanitize')
    def sanitize_html(text):
        """
        Sanitize text to prevent XSS attacks.
        Escapes HTML special characters.
        
        Args:
            text: Text to sanitize
            
        Returns:
            str: Sanitized text
        """
        if text is None:
            return ''
        return html.escape(str(text))
    
    @app.template_filter('inr')
    def format_inr(amount):
        """
        Format amount as Indian Rupees with proper formatting.
        
        Args:
            amount: Numeric amount to format
            
        Returns:
            str: Formatted amount with ₹ symbol
        """
        if amount is None:
            return '₹ 0.00'
        try:
            # Convert to float and format with 2 decimal places
            amount_float = float(amount)
            # Indian number formatting (lakhs and crores)
            formatted = "{:,.2f}".format(amount_float)
            return f'₹ {formatted}'
        except (ValueError, TypeError):
            return '₹ 0.00'


def init_db():
    """
    Initialize the database by creating all tables.
    This function should be called manually if needed.
    """
    app = create_app()
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")


if __name__ == '__main__':
    # Create and run the application
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
