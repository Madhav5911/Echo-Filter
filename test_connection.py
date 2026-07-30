import os
import sys
from db_config import get_db_connection, MYSQL_USER, MYSQL_HOST, MYSQL_PASSWORD, MYSQL_DB

print(f"Connecting to MySQL at {MYSQL_HOST} as user '{MYSQL_USER}'...")

try:
    conn = get_db_connection()
    print(f"Successfully connected to MySQL database '{MYSQL_DB}'!")
    conn.close()
except Exception as e:
    print(f"Connection failed: {e}")
    sys.exit(1)
