from datetime import datetime
from pydantic import BaseModel,ConfigDict
class FoodCreate(BaseModel):
    name: str
    category: str | None = None
    unit: str | None='kg'
class FoodResponse(BaseModel):
    id:int
    name:str
    category:str|None
    unit:str
    is_active:bool
    created_at:datetime

    model_config=ConfigDict(from_attributes=True)
class FoodUpdate(BaseModel):
    name:str|None=None
    category:str|None=None
    unit:str|None=None
