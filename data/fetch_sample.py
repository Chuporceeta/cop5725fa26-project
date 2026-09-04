# fetch_sample.py -- regenerates data/sample.csv; the URL records the exact slice
import json
import urllib.request

import pandas as pd

BASE = ("https://api.openalex.org/works"
        "?filter=primary_topic.field.id:fields/32,publication_year:2025"
        "&sample=1000&seed=5725&per_page=200"
        "&select=id,title,publication_year,cited_by_count,referenced_works_count,fwci,type,language")

rows = []
for page in range(1, 6):
    with urllib.request.urlopen(f"{BASE}&page={page}") as response:
        rows += json.load(response)["results"]
pd.DataFrame(rows).to_csv("data/sample.csv", index=False)
print(f"wrote {len(rows)} rows to data/sample.csv")
