"""GET /v3/application/shops/{shop_id}; OAuth shops_r."""
from .base import Endpoint
ENDPOINTS=[Endpoint("shop_snapshot","/shops/{shop_id}","shops_r",False)]
