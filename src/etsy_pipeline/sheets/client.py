import json
from pathlib import Path
SCOPES=["https://www.googleapis.com/auth/spreadsheets"]
def credentials(value:str):
    from google.oauth2.service_account import Credentials
    info=json.loads(value) if value.lstrip().startswith("{") else json.loads(Path(value).read_text())
    return Credentials.from_service_account_info(info,scopes=SCOPES)
def service(value:str):
    from googleapiclient.discovery import build
    return build("sheets","v4",credentials=credentials(value),cache_discovery=False)
def chunks(rows:list,size:int=500):
    for start in range(0,len(rows),size):yield rows[start:start+size]
