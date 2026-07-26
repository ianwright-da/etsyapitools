#!/usr/bin/env python3
"""Interactive local-only PKCE helper. Never run in Actions."""
import secrets
from etsy_pipeline.config import Settings
from etsy_pipeline.oauth import authorization_url,exchange_code,pkce_pair
s=Settings();verifier,challenge=pkce_pair();redirect="http://localhost:8765/callback";state=secrets.token_urlsafe(24)
print("Open this URL and authorize read access:\n",authorization_url(s.api_key,redirect,["listings_r","transactions_r","shops_r"],state,challenge));code=input("Paste the code query parameter: ").strip();tokens=exchange_code(s.api_key,redirect,code,verifier);print("Authorization succeeded. Store access_token and refresh_token in .env; values are intentionally not printed.")
