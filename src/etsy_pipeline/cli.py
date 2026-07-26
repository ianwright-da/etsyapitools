import argparse,json,sys
from pathlib import Path
from .capability_report import write_reports
from .config import Settings
from .logging_config import configure
from .pipeline import Pipeline
def parser()->argparse.ArgumentParser:
    p=argparse.ArgumentParser(prog="etsy_pipeline");p.add_argument("command",choices=["authorize","verify","collect","sync","run","report-capabilities"]);p.add_argument("--dataset",action="append");p.add_argument("--full-refresh",action="store_true");p.add_argument("--since");p.add_argument("--until");p.add_argument("--no-sheets",action="store_true");p.add_argument("--no-raw",action="store_true");p.add_argument("--dry-run",action="store_true");p.add_argument("--verbose",action="store_true");p.add_argument("--allow-empty-replace",action="store_true");return p
def main(argv:list[str]|None=None)->int:
    a=parser().parse_args(argv);s=Settings();configure("DEBUG" if a.verbose else s.log_level);pipe=Pipeline(s)
    try:
        if a.command=="report-capabilities":result=write_reports(Path("reports"))
        elif a.command=="verify":result=pipe.verify(offline_ok=a.dry_run)
        elif a.command=="collect":result={k:len(v) for k,v in pipe.collect(set(a.dataset or [] ) or None,a.dry_run).items()}
        elif a.command=="sync":result=pipe.sync(a.dry_run)
        elif a.command=="run":result=pipe.run(set(a.dataset or []) or None,a.dry_run,a.no_sheets)
        else:
            from .oauth import authorization_url,pkce_pair
            verifier,challenge=pkce_pair();result={"authorization_url":authorization_url(s.api_key,"http://localhost:8765/callback",["listings_r","transactions_r","shops_r"],"replace-with-random-state",challenge),"pkce_verifier":verifier,"warning":"Keep verifier secret; use scripts/authorize_etsy.py for exchange."}
        print(json.dumps(result,indent=2,default=str));return 0
    except Exception as exc:print(f"ERROR: {exc}",file=sys.stderr);return 1
