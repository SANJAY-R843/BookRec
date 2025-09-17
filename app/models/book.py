from pydantic import BaseModel

class Book(BaseModel):
    id: int
    title: str
    author: str
    genre: str
    cover_image: str
