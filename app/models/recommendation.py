from pydantic import BaseModel

class Recommendation(BaseModel):
    id: int
    user_id: int
    book_id: int
    recommended_at: str
    reason: str
