import json,os,tempfile
from pathlib import Path
SCHEMA_VERSION=1
class StateStore:
    def __init__(self,path:Path):self.path=path
    def load(self)->dict:
        return json.loads(self.path.read_text()) if self.path.exists() else {"schema_version":SCHEMA_VERSION,"collectors":{},"row_hashes":{}}
    def save(self,state:dict,dry_run:bool=False)->None:
        if dry_run:return
        self.path.parent.mkdir(parents=True,exist_ok=True); fd,tmp=tempfile.mkstemp(dir=self.path.parent)
        try:
            with os.fdopen(fd,"w") as f:json.dump(state,f,indent=2,sort_keys=True);f.flush();os.fsync(f.fileno())
            os.replace(tmp,self.path)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
def advance_cursor(state:dict,dataset:str,cursor,success:bool)->dict:
    if success:state.setdefault("collectors",{}).setdefault(dataset,{})["cursor"]=cursor
    return state
