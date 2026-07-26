"""Resilient Etsy Open API v3 application client."""
from dataclasses import dataclass
import time
from typing import Any
from .oauth import refresh_token
from .retry import sleep_for_retry
@dataclass
class EtsyApiError(RuntimeError):
    endpoint:str; status:int; body:Any
    def __str__(self)->str:return f"Etsy request failed: endpoint={self.endpoint} status={self.status} body={self.body}"
class EtsyClient:
    def __init__(self,keystring:str,access_token:str="",refresh_token_value:str="",base_url:str="https://openapi.etsy.com/v3/application",timeout:float=30,session:Any|None=None):
        self.keystring=keystring; self.access_token=access_token; self.refresh_token_value=refresh_token_value; self.base_url=base_url.rstrip("/"); self.timeout=timeout; 
        if session is None:
            import requests
            session = requests.Session()
        self.session=session; self.request_count=0; self.elapsed_seconds=0.0
    def _headers(self)->dict[str,str]:
        h={"x-api-key":self.keystring,"User-Agent":"3UpLabs-private-data-pipeline/1.0"}
        if self.access_token:h["Authorization"]=f"Bearer {self.access_token}"
        return h
    def get(self,path:str,params:dict[str,Any]|None=None)->dict[str,Any]:
        refreshed=False
        for attempt in range(6):
            started=time.monotonic(); r=self.session.get(self.base_url+path,params=params,headers=self._headers(),timeout=self.timeout); self.request_count+=1; self.elapsed_seconds+=time.monotonic()-started
            if r.status_code==401 and self.refresh_token_value and not refreshed:
                tokens=refresh_token(self.keystring,self.refresh_token_value); self.access_token=tokens["access_token"]; self.refresh_token_value=tokens.get("refresh_token",self.refresh_token_value); refreshed=True; continue
            if r.status_code==429 or 500<=r.status_code<600: sleep_for_retry(r.headers.get("Retry-After"),attempt); continue
            if not r.ok:
                try: body=r.json()
                except ValueError: body=r.text[:1000]
                raise EtsyApiError(path,r.status_code,body)
            return r.json()
        raise EtsyApiError(path,r.status_code,"retry budget exhausted")
