import re
from datetime import datetime,timezone
def utc_iso(value:int|float|str|datetime|None)->str|None:
    if value is None:return None
    if isinstance(value,(int,float)): dt=datetime.fromtimestamp(value,timezone.utc)
    elif isinstance(value,str):dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    else:dt=value
    if dt.tzinfo is None:dt=dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00","Z")
def classify_fee(entry_type:str|None,description:str|None)->str:
    text=f"{entry_type or ''} {description or ''}".lower()
    rules=[("Offsite_Ads",r"offsite"),("Etsy_Ads",r"etsy ads|promoted"),("payment_processing_fee",r"processing"),("renewal_fee",r"renew"),("listing_fee",r"listing"),("transaction_fee",r"transaction fee"),("shipping_label",r"shipping label"),("refund",r"refund"),("tax",r"\btax|vat"),("deposit",r"deposit"),("credit",r"credit"),("adjustment",r"adjust") ,("order_revenue",r"sale|order")]
    return next((name for name,pattern in rules if re.search(pattern,text)),"unknown")
def extract_product_fields(rows:list[dict])->dict:
    result={"requested_height_mm":None,"requested_angle_deg":None,"cockpit_brand":None,"cockpit_model":None,"bolt_spacing_mm":None,"color":None,"pad_type":None}
    for row in rows:
        name=str(row.get("property_name","")).lower(); value=row.get("value"); num=row.get("normalized_numeric_value")
        if "height" in name or "stack" in name:result["requested_height_mm"]=num
        elif "angle" in name:result["requested_angle_deg"]=num
        elif "bolt" in name or "spacing" in name:result["bolt_spacing_mm"]=num
        elif "brand" in name:result["cockpit_brand"]=value
        elif "cockpit" in name or "model" in name:result["cockpit_model"]=value
        elif "color" in name or "colour" in name:result["color"]=value
        elif "pad" in name:result["pad_type"]=value
    return result
