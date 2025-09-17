import mysql.connector
from mysql.connector import Error

def test_mysql_connection():
    """Test different combinations of MySQL connection parameters"""
    
    connection_params = [
        {"host": "localhost", "user": "root", "password": ""},
        {"host": "localhost", "user": "root", "password": "root"},
        {"host": "localhost", "user": "root", "password": "password"},
        {"host": "127.0.0.1", "user": "root", "password": ""},
        {"host": "127.0.0.1", "user": "root", "password": "root"},
        {"host": "127.0.0.1", "user": "root", "password": "password"}
    ]
    
    success = False
    
    for params in connection_params:
        try:
            print(f"Trying connection with: {params}")
            conn = mysql.connector.connect(**params)
            
            if conn.is_connected():
                db_info = conn.get_server_info()
                print(f"SUCCESS! Connected to MySQL Server version {db_info}")
                
                cursor = conn.cursor()
                cursor.execute("SELECT DATABASE();")
                record = cursor.fetchone()
                print(f"You're connected to database: {record[0]}")
                
                # Try to list databases
                cursor.execute("SHOW DATABASES;")
                databases = cursor.fetchall()
                print("Available databases:")
                for db in databases:
                    print(f"- {db[0]}")
                
                cursor.close()
                conn.close()
                print("MySQL connection is closed")
                
                print("\nUse these connection parameters in your config.py:")
                print(f"DB_HOST = '{params['host']}'")
                print(f"DB_USER = '{params['user']}'")
                print(f"DB_PASSWORD = '{params['password']}'")
                
                success = True
                break
                
        except Error as e:
            print(f"Error: {e}")
            print()
    
    if not success:
        print("\nFailed to connect with any of the attempted parameters.")
        print("Please check your MySQL installation and credentials.")

if __name__ == "__main__":
    test_mysql_connection()