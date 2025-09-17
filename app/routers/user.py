from fastapi import APIRouter, Depends, HTTPException, Header
from app.db import get_connection
from jose import jwt
from app.config import SECRET_KEY, ALGORITHM
from typing import Optional

router = APIRouter(prefix="/users", tags=["users"])

async def get_current_user(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token_type, token = authorization.split()
    if token_type.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid authentication method")
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return int(user_id)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("/me")
async def get_current_user_profile(user_id: int = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, username, email, created_at FROM Users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get reading statistics
    cursor.execute("SELECT COUNT(*) as total FROM ReadingHistory WHERE user_id = %s", (user_id,))
    total_books_read = cursor.fetchone()['total']
    
    # Get average rating
    cursor.execute("SELECT AVG(rating) as average FROM Ratings WHERE user_id = %s", (user_id,))
    avg_result = cursor.fetchone()
    average_rating = round(avg_result['average'], 1) if avg_result['average'] else 0
    
    # Get favorite genre
    cursor.execute("""
        SELECT g.genre_name, COUNT(*) as count 
        FROM ReadingHistory rh 
        JOIN Books b ON rh.book_id = b.id 
        JOIN BookGenres bg ON b.id = bg.book_id 
        JOIN Genres g ON bg.genre_id = g.id 
        WHERE rh.user_id = %s 
        GROUP BY g.genre_name 
        ORDER BY count DESC 
        LIMIT 1
    """, (user_id,))
    genre_result = cursor.fetchone()
    favorite_genre = genre_result['genre_name'] if genre_result else "No data"
    
    # Add calculated fields to user data
    user['join_date'] = user['created_at'].strftime('%B %Y') if 'created_at' in user and user['created_at'] else 'Unknown'
    user['total_books_read'] = total_books_read
    user['average_rating'] = average_rating
    user['favorite_genre'] = favorite_genre
    
    # Remove created_at as it's already formatted as join_date
    if 'created_at' in user:
        del user['created_at']
        
    return user

@router.get("/history")
async def get_reading_history(user_id: int = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT Books.* FROM ReadingHistory JOIN Books ON ReadingHistory.book_id = Books.id WHERE ReadingHistory.user_id = %s ORDER BY ReadingHistory.read_at DESC", (user_id,))
    return cursor.fetchall()

@router.get("/ratings")
async def get_ratings(user_id: int = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT Books.*, Ratings.rating FROM Ratings JOIN Books ON Ratings.book_id = Books.id WHERE Ratings.user_id = %s ORDER BY Ratings.rated_at DESC", (user_id,))
    return cursor.fetchall()
