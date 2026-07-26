"""GET /v3/application/shops/{shop_id}/receipts; OAuth transactions_r."""
from .base import Endpoint
ENDPOINTS=[Endpoint("receipts","/shops/{shop_id}/receipts","transactions_r",private=True)]
