from fastapi import APIRouter, HTTPException
from app.db import get_connection

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

@router.get("/")
def get_recommendations(user_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    # Example: Recommend books not read/rated by user, matching their most-read genre
    cursor.execute("SELECT genre FROM ReadingHistory JOIN Books ON ReadingHistory.book_id = Books.id WHERE ReadingHistory.user_id = %s GROUP BY genre ORDER BY COUNT(*) DESC LIMIT 1", (user_id,))
    genre_row = cursor.fetchone()
    genre = genre_row['genre'] if genre_row else None
    if genre:
        cursor.execute("SELECT * FROM Books WHERE genre = %s AND id NOT IN (SELECT book_id FROM ReadingHistory WHERE user_id = %s)", (genre, user_id))
        books = cursor.fetchall()
        return books
    else:
        cursor.execute("SELECT * FROM Books LIMIT 5")
        return cursor.fetchall()
