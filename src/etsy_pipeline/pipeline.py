import csv,logging,uuid
from datetime import datetime,timezone
from pathlib import Path
from .capability_report import write_reports
from .collectors.base import collect_endpoint
from .config import Settings
from .etsy_client import EtsyClient
from .storage.local_tables import write_csv_atomic
from .storage.state import StateStore
MODULES=("shop","listings","sections","receipts","payments","ledger","reviews","shipping_profiles","return_policies")
class Pipeline:
    def __init__(self,settings:Settings):self.settings=settings;self.run_id=str(uuid.uuid4());self.log=logging.getLogger(__name__)
    def verify(self,offline_ok:bool=False)->dict:
        checks={"data_directory":True,"etsy_keystring":bool(self.settings.api_key),"etsy_shop_id":self.settings.etsy_shop_id is not None,"oauth_token":bool(self.settings.etsy_access_token.get_secret_value()),"google_configured":bool(self.settings.google_service_account_json.get_secret_value() and self.settings.google_sheets_spreadsheet_id.get_secret_value())}
        self.settings.data_dir.mkdir(parents=True,exist_ok=True)
        if all((checks["etsy_keystring"],checks["etsy_shop_id"])) and not offline_ok:
            EtsyClient(self.settings.api_key,self.settings.etsy_access_token.get_secret_value()).get(f"/shops/{self.settings.etsy_shop_id}")
        return checks
    def collect(self,datasets:set[str]|None=None,dry_run:bool=False)->dict[str,list[dict]]:
        if not self.settings.api_key or self.settings.etsy_shop_id is None:raise ValueError("ETSY_KEYSTRING and ETSY_SHOP_ID are required for collection")
        client=EtsyClient(self.settings.api_key,self.settings.etsy_access_token.get_secret_value(),self.settings.etsy_refresh_token.get_secret_value());out={}; import importlib
        for name in MODULES:
            module=importlib.import_module(f"etsy_pipeline.collectors.{name}")
            for endpoint in module.ENDPOINTS:
                if datasets and endpoint.dataset not in datasets:continue
                rows=collect_endpoint(client,endpoint,self.settings.etsy_shop_id);out[endpoint.dataset]=rows
                write_csv_atomic(self.settings.data_dir/"normalized/current"/f"{endpoint.dataset}.csv",rows)
        if not dry_run:StateStore(self.settings.data_dir/"state/pipeline_state.json").save({"schema_version":1,"last_successful_run":datetime.now(timezone.utc).isoformat(),"run_id":self.run_id,"collectors":{k:{"rows":len(v)} for k,v in out.items()}})
        return out
    def sync(self,dry_run:bool=False)->dict:
        if dry_run:return {"google_writes":0}
        raise RuntimeError("sync requires configured Google credentials; use normal run after configuration")
    def run(self,datasets:set[str]|None=None,dry_run:bool=False,no_sheets:bool=False)->dict:
        if dry_run and (not self.settings.api_key or self.settings.etsy_shop_id is None):write_reports(Path("reports"));return {"dry_run":True,"note":"credential-free validation; no Etsy, Google, or state writes"}
        self.verify();rows=self.collect(datasets,dry_run);sync={"skipped":True} if no_sheets else self.sync(dry_run);return {"rows":{k:len(v) for k,v in rows.items()},"sync":sync}
def load_csvs(root:Path)->dict[str,list[dict]]:
    return {p.stem:list(csv.DictReader(p.open(encoding="utf-8"))) for p in root.glob("*.csv")}
