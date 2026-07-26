"""GET /v3/application/shops/{shop_id}/reviews; API key for public shop reviews."""
from .base import Endpoint
ENDPOINTS=[Endpoint("reviews","/shops/{shop_id}/reviews",None)]
