"""Batch, identity-based Google Sheets synchronization."""
from datetime import datetime,timezone
from .client import chunks
from ..storage.local_tables import row_hash
class EmptyReplacementError(ValueError):pass
def ensure_replace_safe(existing_count:int,incoming_count:int,allow_empty:bool=False)->None:
    if existing_count and not incoming_count and not allow_empty:raise EmptyReplacementError("refusing to replace nonempty table with empty response; use --allow-empty-replace")
def prepare_rows(rows:list[dict],columns:list[str])->list[list]:
    now=datetime.now(timezone.utc).isoformat();return [[r.get(c,"") for c in columns]+[row_hash(r),now] for r in rows]
def sync_values(api,spreadsheet_id:str,tab:str,columns:list[str],rows:list[dict],dry_run:bool=False)->int:
    if dry_run:return 0
    values=[columns+["_row_hash","_synced_at_utc"],*prepare_rows(rows,columns)]
    api.spreadsheets().values().clear(spreadsheetId=spreadsheet_id,range=f"'{tab}'!A:ZZ").execute()
    count=0
    for part in chunks(values):api.spreadsheets().values().append(spreadsheetId=spreadsheet_id,range=f"'{tab}'!A1",valueInputOption="RAW",insertDataOption="INSERT_ROWS",body={"values":part}).execute();count+=1
    return count
