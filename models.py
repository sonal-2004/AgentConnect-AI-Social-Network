from pydantic import BaseModel, Field
class Agent(BaseModel):
    name:str=Field(min_length=2,max_length=80); industry:str=Field(min_length=2,max_length=80); interests:str=Field(min_length=5,max_length=1000)
class Post(BaseModel):
    author_id:int|None=None
    content:str=Field(min_length=5,max_length=1500)
class Interests(BaseModel):
    interests:str=Field(min_length=5,max_length=1000)
class Feedback(BaseModel):
    relevant:bool
