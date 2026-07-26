"""Etsy OAuth 2 authorization-code PKCE and token refresh."""
import base64, hashlib, secrets
from urllib.parse import urlencode
AUTH_URL="https://www.etsy.com/oauth/connect"
TOKEN_URL="https://api.etsy.com/v3/public/oauth/token"
def pkce_pair()->tuple[str,str]:
    verifier=secrets.token_urlsafe(64)[:128]
    challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    return verifier,challenge
def authorization_url(keystring:str,redirect_uri:str,scopes:list[str],state:str,challenge:str)->str:
    return AUTH_URL+"?"+urlencode({"response_type":"code","redirect_uri":redirect_uri,"scope":" ".join(scopes),"client_id":keystring,"state":state,"code_challenge":challenge,"code_challenge_method":"S256"})
def exchange_code(keystring:str,redirect_uri:str,code:str,verifier:str)->dict:
    import requests
    r=requests.post(TOKEN_URL,data={"grant_type":"authorization_code","client_id":keystring,"redirect_uri":redirect_uri,"code":code,"code_verifier":verifier},timeout=30); r.raise_for_status(); return r.json()
def refresh_token(keystring:str,token:str)->dict:
    import requests
    r=requests.post(TOKEN_URL,data={"grant_type":"refresh_token","client_id":keystring,"refresh_token":token},timeout=30); r.raise_for_status(); return r.json()
