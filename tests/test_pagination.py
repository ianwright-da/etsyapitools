from etsy_pipeline.pagination import paginate
def test_pagination():
 def fetch(p):return {"count":3,"results":[{"id":x} for x in range(p["offset"],min(p["offset"]+2,3))]}
 assert [x["id"] for x in paginate(fetch,2)]==[0,1,2]
