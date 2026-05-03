import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "pass@123",
    "database": "attendance",
    "port": 3306
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)