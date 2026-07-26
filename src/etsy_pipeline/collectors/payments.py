"""GET /v3/application/shops/{shop_id}/payments; OAuth transactions_r."""
from .base import Endpoint
ENDPOINTS=[Endpoint("payments","/shops/{shop_id}/payments","transactions_r",private=True)]
