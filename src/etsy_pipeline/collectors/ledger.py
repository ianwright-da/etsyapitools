"""GET /v3/application/shops/{shop_id}/payment-account/ledger-entries; OAuth transactions_r."""
from .base import Endpoint
ENDPOINTS=[Endpoint("ledger_entries","/shops/{shop_id}/payment-account/ledger-entries","transactions_r",private=True)]
