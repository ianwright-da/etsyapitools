from decimal import Decimal
def flatten_money(money:dict|None,prefix:str="price")->dict:
    money=money or {}; amount=money.get("amount"); divisor=money.get("divisor"); currency=money.get("currency_code")
    value=str(Decimal(amount)/Decimal(divisor)) if amount is not None and divisor else None
    return {f"{prefix}_amount":amount,f"{prefix}_divisor":divisor,f"{prefix}_currency":currency,f"{prefix}_value":value}
