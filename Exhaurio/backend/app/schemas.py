from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl, ConfigDict
NETWORKS={"ethereum","bsc","polygon","base","tron","solana"}
class CampaignCreate(BaseModel):
    slug: str=Field(min_length=3,max_length=100,pattern=r"^[a-zA-Z0-9-]+$")
    title: str=Field(min_length=3,max_length=200)
    description: str=""
    network: str
    token_symbol: str=Field(min_length=2,max_length=24)
    token_contract: str|None=None
    allocation: str="0"
    destination_url: HttpUrl
    starts_at: datetime|None=None
    ends_at: datetime|None=None
    is_active: bool=False
class CampaignOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; slug:str; title:str; description:str; network:str; token_symbol:str
    token_contract:str|None; allocation:str; destination_url:str; is_active:bool
class EligibilityRequest(BaseModel):
    campaign_id:int
    network:str
    wallet_address:str=Field(min_length=10,max_length=128)
class BalanceOut(BaseModel):
    network:str; address:str; asset:str; raw_balance:str; formatted_balance:str
    note:str=""
