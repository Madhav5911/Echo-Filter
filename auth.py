"""
Echo Filter - Authentication & User Management Module
------------------------------------------------------
Handles user registration, password hashing (SHA-256 with salt),
and authentication against the MySQL database.
"""

import hashlib
import os
import secrets
from db_config import get_db_connection


def hash_password(password: str, salt: str = None) -> tuple[str, str]:
    if not salt:
        salt = secrets.token_hex(16)
    salted = (password + salt).encode("utf-8")
    pwd_hash = hashlib.sha256(salted).hexdigest()
    return pwd_hash, salt


def init_users_table():
    """Ensure the users table exists in MySQL and seed default admin account."""
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(64) NOT NULL,
                salt VARCHAR(32) NOT NULL,
                role VARCHAR(20) DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
        """)
        
        # Check if default admin user exists
        cur.execute("SELECT id FROM users WHERE username = 'admin';")
        if not cur.fetchone():
            pwd_hash, salt = hash_password("admin123")
            cur.execute("""
                INSERT INTO users (username, email, password_hash, salt, role)
                VALUES (%s, %s, %s, %s, %s);
            """, ("admin", "admin@echofilter.com", pwd_hash, salt, "admin"))
    conn.close()


def register_user(username: str, email: str, password: str) -> tuple[bool, str]:
    username = username.strip()
    email = email.strip().lower()
    if not username or not email or not password:
        return False, "All fields are required."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    
    init_users_table()
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE username = %s OR email = %s;", (username, email))
            if cur.fetchone():
                return False, "Username or Email already exists."
            
            pwd_hash, salt = hash_password(password)
            cur.execute("""
                INSERT INTO users (username, email, password_hash, salt, role)
                VALUES (%s, %s, %s, %s, 'user');
            """, (username, email, pwd_hash, salt))
        return True, "Account registered successfully! Please log in."
    except Exception as e:
        return False, f"Registration failed: {str(e)}"
    finally:
        conn.close()


def authenticate_user(username_or_email: str, password: str) -> tuple[bool, dict | str]:
    identifier = username_or_email.strip()
    if not identifier or not password:
        return False, "Please enter both username/email and password."
    
    init_users_table()
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM users WHERE username = %s OR email = %s;",
                (identifier, identifier.lower())
            )
            user = cur.fetchone()
            if not user:
                return False, "Invalid username/email or password."
            
            pwd_hash, _ = hash_password(password, user["salt"])
            if pwd_hash == user["password_hash"]:
                user_info = {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"],
                    "role": user["role"],
                }
                return True, user_info
            else:
                return False, "Invalid username/email or password."
    except Exception as e:
        return False, f"Authentication error: {str(e)}"
    finally:
        conn.close()


# Ensure users table is ready on module import
try:
    init_users_table()
except Exception as e:
    pass
