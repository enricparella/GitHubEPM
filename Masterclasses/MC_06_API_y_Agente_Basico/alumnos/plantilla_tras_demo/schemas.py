from pydantic import BaseModel, Field


class Item(BaseModel):
    id: int = Field(ge=1)
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)


class AskIn(BaseModel):
    question: str = Field(max_length=500)


class AskOut(BaseModel):
    answer: str
