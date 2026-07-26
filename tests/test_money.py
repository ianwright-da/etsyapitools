from etsy_pipeline.transforms.money import flatten_money
def test_money():assert flatten_money({"amount":1234,"divisor":100,"currency_code":"USD"})["price_value"]=="12.34"
