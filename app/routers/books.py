from fastapi import APIRouter, Query
from app.db import get_connection
from app.schemas.book import BookOut

router = APIRouter(prefix="/books", tags=["books"])

@router.get("/search", response_model=list[BookOut])
def search_books(title: str = Query(None), author: str = Query(None), genre: str = Query(None)):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    query = "SELECT * FROM Books WHERE 1=1"
    params = []
    if title:
        query += " AND title LIKE %s"
        params.append(f"%{title}%")
    if author:
        query += " AND author LIKE %s"
        params.append(f"%{author}%")
    if genre:
        query += " AND genre LIKE %s"
        params.append(f"%{genre}%")
    cursor.execute(query, params)
    books = cursor.fetchall()
    return [BookOut(**book) for book in books]
