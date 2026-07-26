import json,re
from typing import Any
_NUM=re.compile(r"(?<!\d)(-?\d+(?:\.\d+)?)\s*(mm|millimeters?|°|deg(?:rees?)?)?",re.I)
def flatten_variations(transaction:dict[str,Any])->list[dict[str,Any]]:
    out=[]
    for variation in transaction.get("variations") or []:
        value=str(variation.get("formatted_value") or variation.get("value") or "")
        match=_NUM.search(value); unit=None
        if match and match.group(2): unit="mm" if match.group(2).lower().startswith(("m","mill")) else "deg"
        out.append({"transaction_id":transaction.get("transaction_id"),"receipt_id":transaction.get("receipt_id"),"listing_id":transaction.get("listing_id"),"property_id":variation.get("property_id"),"property_name":variation.get("formatted_name") or variation.get("property_name"),"value_id":variation.get("value_id"),"value":value,"normalized_numeric_value":float(match.group(1)) if match else None,"normalized_unit":unit})
    return out
def variations_json(transaction:dict)->str:return json.dumps(transaction.get("variations") or [],sort_keys=True,separators=(",",":"))
