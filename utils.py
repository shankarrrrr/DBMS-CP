"""
Utility functions for the Bank Management System.
Includes input sanitization and validation helpers.
"""

import html
import re


def sanitize_input(text, max_length=None):
    """
    Sanitize user input to prevent XSS attacks.
    
    - Strips leading/trailing whitespace
    - Escapes HTML special characters
    - Optionally limits length
    - Removes control characters
    
    Args:
        text (str): Input text to sanitize
        max_length (int, optional): Maximum allowed length
        
    Returns:
        str: Sanitized text
    """
    if text is None:
        return ''
    
    # Convert to string and strip whitespace
    text = str(text).strip()
    
    # Remove control characters (except newlines and tabs for textarea inputs)
    text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)
    
    # Escape HTML special characters
    text = html.escape(text)
    
    # Limit length if specified
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text


def sanitize_email(email):
    """
    Sanitize and normalize email address.
    
    Args:
        email (str): Email address to sanitize
        
    Returns:
        str: Sanitized email in lowercase
    """
    if email is None:
        return ''
    
    # Strip whitespace and convert to lowercase
    email = str(email).strip().lower()
    
    # Remove any HTML tags or special characters
    email = re.sub(r'[<>"\']', '', email)
    
    return email


def sanitize_numeric(value, allow_negative=False, allow_decimal=True):
    """
    Sanitize numeric input.
    
    Args:
        value: Numeric value to sanitize
        allow_negative (bool): Whether to allow negative numbers
        allow_decimal (bool): Whether to allow decimal points
        
    Returns:
        str: Sanitized numeric string
    """
    if value is None:
        return ''
    
    # Convert to string and strip whitespace
    value = str(value).strip()
    
    # Remove any non-numeric characters except minus and decimal point
    if allow_decimal:
        value = re.sub(r'[^\d.\-]', '', value)
    else:
        value = re.sub(r'[^\d\-]', '', value)
    
    # Remove minus sign if not allowed
    if not allow_negative:
        value = value.replace('-', '')
    
    # Ensure only one decimal point
    if allow_decimal and value.count('.') > 1:
        parts = value.split('.')
        value = parts[0] + '.' + ''.join(parts[1:])
    
    # Ensure minus sign is only at the beginning
    if allow_negative and '-' in value:
        value = '-' + value.replace('-', '')
    
    return value


def validate_account_number(account_number):
    """
    Validate account number format.
    
    Args:
        account_number: Account number to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        account_num = int(account_number)
        return 1000000000 <= account_num <= 9999999999
    except (ValueError, TypeError):
        return False


def validate_email_format(email):
    """
    Validate email format using regex.
    
    Args:
        email (str): Email address to validate
        
    Returns:
        bool: True if valid format, False otherwise
    """
    if not email:
        return False
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_pattern, email))


def validate_phone_format(phone):
    """
    Validate phone number format.
    
    Args:
        phone (str): Phone number to validate
        
    Returns:
        bool: True if valid format, False otherwise
    """
    if not phone:
        return False
    
    # Allow digits, spaces, hyphens, parentheses, and optional + prefix
    # Must have at least 10 digits total
    phone_pattern = r'^\+?[\d\s\-\(\)]{10,20}$'
    if not re.match(phone_pattern, phone):
        return False
    
    # Count actual digits (must be between 10-15)
    digit_count = len(re.sub(r'[^\d]', '', phone))
    return 10 <= digit_count <= 15
