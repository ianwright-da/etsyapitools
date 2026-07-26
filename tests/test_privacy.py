from etsy_pipeline.transforms.privacy import hash_buyer,postal_prefix,remove_sensitive
def test_hash_stable_and_salted():assert hash_buyer(12,"x")==hash_buyer(12,"x")!=hash_buyer(12,"y")
def test_redaction():
 assert postal_prefix(" ab12 9xy ")=="AB1"
 assert remove_sensitive({"email":"x","tracking_code":"123","safe":1})=={"safe":1}
