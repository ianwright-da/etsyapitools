"""Collector primitives. Paths below map to official Etsy Open API v3 operation paths."""
from dataclasses import dataclass
from typing import Any
from ..pagination import paginate
@dataclass(frozen=True)
class Endpoint:
    dataset:str; path:str; scope:str|None; paginated:bool=True; private:bool=False

def collect_endpoint(client,endpoint:Endpoint,shop_id:int,params:dict[str,Any]|None=None)->list[dict]:
    path=endpoint.path.format(shop_id=shop_id)
    if not endpoint.paginated:
        body=client.get(path,params); result=body.get("results",body)
        return result if isinstance(result,list) else [result]
    return list(paginate(lambda page:client.get(path,{**(params or {}),**page})))
