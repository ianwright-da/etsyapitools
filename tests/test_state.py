from etsy_pipeline.storage.state import advance_cursor
def test_cursor_only_on_success():
 state={};advance_cursor(state,"receipts",1,False);assert state=={}
 advance_cursor(state,"receipts",1,True);assert state["collectors"]["receipts"]["cursor"]==1
