import pytest
from etsy_pipeline.sheets.client import chunks
from etsy_pipeline.sheets.sync import EmptyReplacementError,ensure_replace_safe
from etsy_pipeline.storage.local_tables import keyed_upsert,row_hash
def test_upsert_and_hash():
 assert keyed_upsert([{"id":1,"v":"a"}],[{"id":1,"v":"b"}],("id",))==[{"id":1,"v":"b"}]
 assert row_hash({"b":2,"a":1})==row_hash({"a":1,"b":2})
def test_safety_chunking():
 with pytest.raises(EmptyReplacementError):ensure_replace_safe(2,0)
 assert list(chunks(list(range(5)),2))==[[0,1],[2,3],[4]]
