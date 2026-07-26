import csv,hashlib,json,os,tempfile
from pathlib import Path
from typing import Any
def row_hash(row:dict[str,Any])->str:return hashlib.sha256(json.dumps(row,sort_keys=True,default=str,separators=(",",":")).encode()).hexdigest()
def keyed_upsert(existing:list[dict],incoming:list[dict],keys:tuple[str,...])->list[dict]:
    out={tuple(str(r.get(k,"")) for k in keys):r for r in existing}
    for row in incoming:out[tuple(str(row.get(k,"")) for k in keys)]=row
    return [out[k] for k in sorted(out)]
def write_csv_atomic(path:Path,rows:list[dict],columns:list[str]|None=None)->None:
    path.parent.mkdir(parents=True,exist_ok=True); columns=columns or sorted({k for r in rows for k in r})
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".tmp-")
    try:
        with os.fdopen(fd,"w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=columns,extrasaction="ignore"); w.writeheader(); w.writerows(rows); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
