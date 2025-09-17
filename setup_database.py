import mysql.connector
from mysql.connector import Error
import os
import time
from app.config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

def create_database():
    try:
        # Connect to MySQL server (without specifying database)
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )
        
        if conn.is_connected():
            cursor = conn.cursor()
            
            # Check if database exists
            cursor.execute(f"SHOW DATABASES LIKE '{DB_NAME}'")
            result = cursor.fetchone()
            
            if not result:
                # Create database
                cursor.execute(f"CREATE DATABASE {DB_NAME}")
                print(f"Database '{DB_NAME}' created successfully")
            else:
                print(f"Database '{DB_NAME}' already exists")
            
            # Connect to the database
            cursor.execute(f"USE {DB_NAME}")
            
            # Create Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create Books table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Books (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    author VARCHAR(100) NOT NULL,
                    description TEXT,
                    cover_url VARCHAR(255),
                    published_year INT
                )
            """)
            
            # Create Genres table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Genres (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    genre_name VARCHAR(50) UNIQUE NOT NULL
                )
            """)
            
            # Create BookGenres table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS BookGenres (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    book_id INT,
                    genre_id INT,
                    FOREIGN KEY (book_id) REFERENCES Books(id),
                    FOREIGN KEY (genre_id) REFERENCES Genres(id)
                )
            """)
            
            # Create ReadingHistory table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ReadingHistory (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    book_id INT,
                    read_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES Users(id),
                    FOREIGN KEY (book_id) REFERENCES Books(id)
                )
            """)
            
            # Create Ratings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Ratings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    book_id INT,
                    rating INT CHECK (rating >= 1 AND rating <= 5),
                    rated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES Users(id),
                    FOREIGN KEY (book_id) REFERENCES Books(id)
                )
            """)
            
            # Create Recommendations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Recommendations (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    book_id INT,
                    score FLOAT,
                    recommended_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES Users(id),
                    FOREIGN KEY (book_id) REFERENCES Books(id)
                )
            """)
            
            # Insert sample genres
            cursor.execute("INSERT IGNORE INTO Genres (genre_name) VALUES ('Fantasy'), ('Mystery'), ('Romance'), ('Science Fiction'), ('Thriller'), ('Historical'), ('Biography'), ('Self-help'), ('Horror'), ('Adventure')")
            
            print("All tables created successfully")
            
            conn.commit()
            
    except Error as e:
        print(f"Error: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
            print("MySQL connection is closed")

if __name__ == "__main__":
    # Try multiple times in case MySQL isn't ready yet
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            create_database()
            break
        except Error as e:
            if attempt < max_attempts - 1:
                print(f"Attempt {attempt + 1} failed: {e}")
                print("Waiting 2 seconds before retrying...")
                time.sleep(2)
            else:
                print(f"Failed to connect after {max_attempts} attempts: {e}")