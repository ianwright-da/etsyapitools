"""GET /v3/application/shops/{shop_id}/policies/return; OAuth shops_r."""
from .base import Endpoint
ENDPOINTS=[Endpoint("return_policies","/shops/{shop_id}/policies/return","shops_r")]
