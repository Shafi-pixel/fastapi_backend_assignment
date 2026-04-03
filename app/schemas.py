from pydantic import BaseModel, Field

# -------- USER --------
class UserCreate(BaseModel):
    name: str
    email: str
    role: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

    class Config:
        orm_mode = True


# -------- TRANSACTION --------
class TransactionCreate(BaseModel):
    amount: float = Field(gt=0)
    type: str
    category: str
    user_id: int


class TransactionResponse(BaseModel):
    id: int
    amount: float
    type: str
    category: str
    user_id: int

    class Config:
        orm_mode = True
        