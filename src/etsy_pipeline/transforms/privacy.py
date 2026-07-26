import hashlib,hmac
SENSITIVE={"name","first_line","second_line","email","address_line_1","address_line_2","tracking_code","tracking_number","formatted_address"}
def hash_buyer(value:str|int|None,salt:str)->str|None:
    if value is None:return None
    if not salt:raise ValueError("BUYER_HASH_SALT is required")
    return hmac.new(salt.encode(),str(value).encode(),hashlib.sha256).hexdigest()
def postal_prefix(value:str|None)->str|None:
    return "".join((value or "").strip().upper().split())[:3] or None
def remove_sensitive(value):
    if isinstance(value,dict):return {k:remove_sensitive(v) for k,v in value.items() if k.lower() not in SENSITIVE}
    if isinstance(value,list):return [remove_sensitive(x) for x in value]
    return value
