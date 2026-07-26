"""GET /v3/application/shops/{shop_id}/listings; OAuth listings_r for non-active states."""
from .base import Endpoint
ENDPOINTS=[Endpoint("listings_current","/shops/{shop_id}/listings","listings_r")]
