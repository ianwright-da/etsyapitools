import json,os,tempfile
from datetime import datetime,timezone
from pathlib import Path
from typing import Any
SECRET_KEYS={"access_token","refresh_token","x-api-key","authorization"}
def write_raw(root:Path,resource:str,endpoint:str,params:dict[str,Any],status:int,payload:Any,private:bool=False)->Path:
    day=datetime.now(timezone.utc).date().isoformat(); target=root/("private_raw" if private else "raw")/day/resource; target.mkdir(parents=True,exist_ok=True)
    body={"request_timestamp":datetime.now(timezone.utc).isoformat(),"endpoint_path":endpoint,"request_parameters":{k:v for k,v in params.items() if k.lower() not in SECRET_KEYS},"http_status":status,"response_payload":payload,"pagination_metadata":{k:payload.get(k) for k in ("count","pagination") if isinstance(payload,dict) and k in payload}}
    path=target/f"{datetime.now(timezone.utc).strftime('%H%M%S%f')}.json"; fd,tmp=tempfile.mkstemp(dir=target)
    with os.fdopen(fd,"w") as f:json.dump(body,f,ensure_ascii=False);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path);return path
