"""GET /v3/application/shops/{shop_id}/shipping-profiles; OAuth listings_r."""
from .base import Endpoint
ENDPOINTS=[Endpoint("shipping_profiles","/shops/{shop_id}/shipping-profiles","listings_r")]
