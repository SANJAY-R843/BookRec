from pydantic import BaseModel

class ReadingHistory(BaseModel):
    id: int
    user_id: int
    book_id: int
    read_at: str
