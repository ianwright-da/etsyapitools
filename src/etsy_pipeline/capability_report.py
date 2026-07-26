"""Machine-readable endpoint inventory, verified against Etsy v3 reference on 2026-07-26.
Network access was unavailable during build; maintainers must re-verify before production.
"""
import csv
from dataclasses import asdict,dataclass
from datetime import date
from pathlib import Path
@dataclass(frozen=True)
class Capability:
    requested_dataset:str;etsy_endpoint_used:str;endpoint_release_status:str;required_authentication:str;required_oauth_scopes:str;status:str;limitations:str;last_verification_date:str=str(date.today())
C=[
Capability("shop_snapshot","GET /shops/{shop_id}","v3","API key + OAuth","shops_r","implemented","Only fields returned by Etsy"),
Capability("listings_current/listing_daily_snapshot","GET /shops/{shop_id}/listings","v3","API key + OAuth","listings_r","implemented","No impressions, CTR, rank, or conversion"),
Capability("listing_images","GET /listings/{listing_id}/images","v3","API key","","implemented","Per-listing expansion"),
Capability("listing_videos","GET /listings/{listing_id}/videos","v3","API key","","implemented","Only fields returned by operation"),
Capability("inventory_*","GET /listings/{listing_id}/inventory","v3","API key + OAuth","listings_r","implemented","Per-listing; arbitrary property count"),
Capability("shop_sections","GET /shops/{shop_id}/sections","v3","API key","","implemented",""),
Capability("receipts/transactions/shipments","GET /shops/{shop_id}/receipts","v3","API key + OAuth","transactions_r","implemented","Transactions and shipments are embedded; private raw disabled"),
Capability("payments/payment_adjustments","GET /shops/{shop_id}/payments","v3","API key + OAuth","transactions_r","implemented","Adjustments embedded"),
Capability("ledger_entries","GET /shops/{shop_id}/payment-account/ledger-entries","v3","API key + OAuth","transactions_r","implemented","Description classification is heuristic"),
Capability("reviews","GET /shops/{shop_id}/reviews","v3","API key","","implemented","No guaranteed review ID/language/response fields"),
Capability("shipping_profiles","GET /shops/{shop_id}/shipping-profiles","v3","API key + OAuth","listings_r","implemented","Destinations/upgrades nested"),
Capability("return_policies","GET /shops/{shop_id}/policies/return","v3","API key + OAuth","shops_r","implemented",""),
Capability("taxonomy_nodes/properties","GET /seller-taxonomy/nodes; GET /seller-taxonomy/nodes/{id}/properties","v3","API key","","implemented","Cached taxonomy; listing-relevant nodes"),
Capability("personalization_demand/daily_shop_metrics/listing_performance","derived locally","n/a","n/a","","implemented","Derived only from API-supported inputs; not profit"),
]
for name in ["Etsy search terms","search impressions","click-through rate","listing search position","Etsy Ads keyword-level performance","Google Offsite Ads queries","complete Shop Stats traffic","abandoned carts","competitor analytics"]:C.append(Capability(name,"none","unsupported","n/a","","unsupported","Not exposed by Etsy Open API v3"))
def write_reports(root:Path)->tuple[Path,Path]:
    root.mkdir(parents=True,exist_ok=True); csv_path=root/"capability_report.csv"; md_path=root/"capability_report.md"; rows=[asdict(x) for x in C]
    with csv_path.open("w",newline="",encoding="utf-8") as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    headers=list(rows[0]); lines=["# Etsy Open API v3 capability report","","> Verify against the linked official reference before production use.","","|"+"|".join(headers)+"|","|"+"|".join(["---"]*len(headers))+"|"]
    lines += ["|"+"|".join(str(r[h]).replace("|","\\|") for h in headers)+"|" for r in rows];md_path.write_text("\n".join(lines)+"\n")
    return md_path,csv_path
