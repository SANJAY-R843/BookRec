from fastapi import APIRouter, HTTPException
from app.db import get_connection

router = APIRouter(prefix="/rating", tags=["rating"])

@router.post("/")
def rate_book(user_id: int, book_id: int, rating: int):
    if rating < 1 or rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO Ratings (user_id, book_id, rating) VALUES (%s, %s, %s)", (user_id, book_id, rating))
    conn.commit()
    return {"message": "Rating submitted"}
