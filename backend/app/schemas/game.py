from pydantic import BaseModel, Field

class Trade(BaseModel):
    store_id:int=1;product_id:int;quantity:int=Field(gt=0,le=5000)
class Price(BaseModel):
    store_id:int=1;product_id:int;price:int=Field(gt=0,le=1000000)
class Money(BaseModel):
    store_id:int=1;amount:int=Field(gt=0,le=100000000)
class Days(BaseModel): days:int=Field(ge=1,le=90)
class RuleIn(BaseModel):
    store_id:int=1;product_id:int;enabled:bool=True;minimum:int=Field(ge=0,le=5000);target:int=Field(gt=0,le=5000);adaptive:bool=True
class Expand(BaseModel): store_id:int=1
class Alpha(BaseModel): alpha:float=Field(gt=0,le=1)

