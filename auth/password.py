"""
CV Architect Pro - Password Hashing
Secure password hashing using bcrypt directly (no passlib dependency).
"""

import bcrypt


def hash_password(password: str) -> str:
    """
    Hash a plain-text password using bcrypt.
    Truncates to 72 bytes as required by bcrypt.
    """
    # bcrypt has a 72-byte limit
    password_bytes = password.encode('utf-8')[:72]
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain-text password against a bcrypt hash.
    """
    try:
        password_bytes = plain_password.encode('utf-8')[:72]
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False
