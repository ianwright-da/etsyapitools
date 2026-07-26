from pydantic import BaseModel,ConfigDict
class ApiModel(BaseModel):model_config=ConfigDict(extra="allow")
class Money(ApiModel):amount:int;divisor:int;currency_code:str
