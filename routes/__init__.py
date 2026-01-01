"""
Routes package initialization.
This module imports and exposes all blueprints for the application.
"""

from flask import Blueprint

# Create blueprints (will be implemented in separate modules)
auth_bp = Blueprint('auth', __name__)
customer_bp = Blueprint('customer', __name__)
admin_bp = Blueprint('admin', __name__)

# Import routes to register them with blueprints
# These imports will be uncommented as the route modules are created
from . import auth
from . import customer
from . import admin

__all__ = ['auth_bp', 'customer_bp', 'admin_bp']
