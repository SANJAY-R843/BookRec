from pydantic import BaseModel

class BookOut(BaseModel):
    id: int
    title: str
    author: str
    genre: str
    cover_image: str
