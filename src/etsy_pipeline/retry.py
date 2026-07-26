import time
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone
def retry_delay(retry_after:str|None,attempt:int)->float:
    if retry_after:
        try:return max(0,float(retry_after))
        except ValueError:
            try:return max(0,(parsedate_to_datetime(retry_after)-datetime.now(timezone.utc)).total_seconds())
            except (TypeError,ValueError):pass
    return min(60,2**attempt)
def sleep_for_retry(retry_after:str|None,attempt:int)->None: time.sleep(retry_delay(retry_after,attempt))
