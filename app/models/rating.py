from pydantic import BaseModel

class Rating(BaseModel):
    id: int
    user_id: int
    book_id: int
    rating: int
    rated_at: str
