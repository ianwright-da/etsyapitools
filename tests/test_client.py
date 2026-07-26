from unittest.mock import Mock,patch
from etsy_pipeline.etsy_client import EtsyClient
def response(status,body,headers=None):
 r=Mock(status_code=status,ok=status<400,headers=headers or {});r.json.return_value=body;return r
@patch("etsy_pipeline.etsy_client.sleep_for_retry")
def test_429_retry(sleep):
 session=Mock();session.get.side_effect=[response(429,{}, {"Retry-After":"0"}),response(200,{"ok":1})]
 assert EtsyClient("key",session=session).get("/x")=={"ok":1};assert sleep.called
@patch("etsy_pipeline.etsy_client.refresh_token",return_value={"access_token":"new","refresh_token":"next"})
def test_refresh(refresh):
 session=Mock();session.get.side_effect=[response(401,{}),response(200,{"ok":1})];client=EtsyClient("key","old","refresh",session=session)
 assert client.get("/x")=={"ok":1};assert client.access_token=="new"
