from pydantic import BaseModel, Field


class OpenQueue(BaseModel):
    store_id: int = Field(default=1, gt=0)


class CustomerAction(OpenQueue):
    order_id: int = Field(gt=0)
