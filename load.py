import os
import sys
import psycopg
import json
import urllib.request
import pandas as pd
import time


def fetch_data(max_rows):
    WORKS = ("https://api.openalex.org/works?filter=primary_topic.field.id:fields/32,publication_year:2025"
        "&select=id,title,type,language,publication_date,authorships,locations,topics,funders"
        "&sample=800&seed=5725&per_page=200&page=%s")
        
    CITATIONS = ("https://api.openalex.org/works?filter=cited_by:%s"
                 "&select=id,title,type,language,publication_date,authorships,locations,topics,funders"
                 "&per_page=200")
    
    os.makedirs("data/raw/", exist_ok=True)
    for filename in ["works", "authors", "authorships", "institutions", "affiliations", "sources", "locations", "topics", "work_topics", "citations", "funders", "funding"]:
        if os.path.exists(f"data/raw/{filename}.csv"):
            os.remove(f"data/raw/{filename}.csv")
    
    next_cursor = "*"
    progress = 0
    num_references = 0
    write_header = True
    
    author_ids = set()
    institution_ids = set()
    source_ids = set()
    topic_ids = set()
    funder_ids = set()
    
    num_rows = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    
    for i in range(1, 5):
        works = []
        authors = []
        authorships = []
        institutions = []
        affiliations = []
        sources = []
        locations = []
        topics = []
        work_topics = []
        references = []
        funders = []
        funding = []

        
        def process(work):
            works.append({key:val for key,val in work.items() if key in ["id","title","type","language","publication_date"]})
            
            insts = [] # manually aggregate affiliated institutions since the OpenAlex field isn't populated for most works
            for authorship in work["authorships"]:
                insts += authorship["institutions"]
                author = authorship["author"]
                if author["id"]: # Only record authors with an associated id
                    if author['id'] not in author_ids:
                        author_ids.add(author['id'])
                        authors.append({"id":author["id"], "name":author["display_name"]})
                    authorships.append({"work_id":work["id"], "author_id":author["id"], "author_position":authorship["author_position"], "is_corresponding":authorship["is_corresponding"]})
                
                        
            for institution in insts:
                if institution['id'] not in institution_ids:
                    institution_ids.add(institution['id'])
                    institutions.append({"id":institution["id"], "name":institution["display_name"], "type":institution["type"]})
                affiliations.append({"work_id":work["id"], "institution_id":institution["id"]})
            
            for location in work["locations"]:
                source = location["source"]
                if source: # Only record a location if it has an associated source
                    if source['id'] not in source_ids:
                        source_ids.add(source['id'])
                        sources.append({"id":source["id"], "name":source["display_name"], "type":source["type"]})
                    locations.append({"work_id":work["id"], "source_id":source["id"], "is_oa":location["is_oa"], "is_published":location["is_published"]})
            
            for topic in work["topics"]:
                if topic['id'] not in topic_ids:
                    topic_ids.add(topic['id'])
                    topics.append({"id":topic["id"], "name":topic["display_name"], "subfield":topic["subfield"]["display_name"]})
                work_topics.append({"work_id":work["id"], "topic_id":topic["id"], "score":topic["score"]})
            
            for funder in work["funders"]:
                if funder['id'] not in funder_ids:
                    funder_ids.add(funder['id'])
                    funders.append({"id":funder["id"], "name":funder["display_name"]})
                funding.append({"work_id":work["id"], "funder_id":funder["id"]})

        for attempt1 in range(1,4):
            try:
                with urllib.request.urlopen(WORKS % i) as response:
                    loaded = json.load(response)

                    for work in loaded["results"]:
                        process(work)
                        
                        for attempt2 in range(1,4):
                            try:
                                with urllib.request.urlopen(CITATIONS % work['id'][21:]) as response:
                                    for reference in json.load(response)['results']:
                                        process(reference)
                                        references.append({"work_id":work["id"], "reference_id":reference['id']})
                                        num_references += 1
                                        print(f'\rProgress: {progress}/{loaded["meta"]["count"]} works fetched + {num_references} referenced works', end='', flush=True)
                                progress += 1
                                print(f'\rProgress: {progress}/{loaded["meta"]["count"]} works fetched + {num_references} referenced works', end='', flush=True)
                                break
                            except OSError:
                                if attempt2 == 3:
                                    raise
                                time.sleep(2*attempt2)
                break
            except OSError:
                if attempt1 == 3:
                    raise
                time.sleep(2*attempt1)

        pd.DataFrame(works).to_csv("data/raw/works.csv", mode='a',index=False,header=write_header)
        num_rows[0] += len(works)
        pd.DataFrame(authors).to_csv("data/raw/authors.csv", mode='a',index=False,header=write_header)
        num_rows[1] += len(authors)
        pd.DataFrame(authorships).to_csv("data/raw/authorships.csv", mode='a',index=False,header=write_header)
        num_rows[2] += len(authorships)
        pd.DataFrame(institutions).to_csv("data/raw/institutions.csv", mode='a',index=False,header=write_header)
        num_rows[3] += len(institutions)
        pd.DataFrame(affiliations).to_csv("data/raw/affiliations.csv", mode='a',index=False,header=write_header)
        num_rows[4] += len(affiliations)
        pd.DataFrame(sources).to_csv("data/raw/sources.csv", mode='a',index=False,header=write_header)
        num_rows[5] += len(sources)
        pd.DataFrame(locations).to_csv("data/raw/locations.csv", mode='a',index=False,header=write_header)
        num_rows[6] += len(locations)
        pd.DataFrame(topics).to_csv("data/raw/topics.csv", mode='a',index=False,header=write_header)
        num_rows[7] += len(topics)
        pd.DataFrame(work_topics).to_csv("data/raw/work_topics.csv", mode='a',index=False,header=write_header)
        num_rows[8] += len(work_topics)
        pd.DataFrame(references).to_csv("data/raw/citations.csv", mode='a',index=False,header=write_header)
        num_rows[9] += len(references)
        pd.DataFrame(funders).to_csv("data/raw/funders.csv", mode='a',index=False,header=write_header)
        num_rows[10] += len(funders)
        pd.DataFrame(funding).to_csv("data/raw/funding.csv", mode='a',index=False,header=write_header)
        num_rows[11] += len(funding)
        write_header = False
        
        if max(num_rows) > max_rows:
            break

    print()
    for filename in ["works", "authors", "authorships", "institutions", "affiliations", "sources", "locations", "topics", "work_topics", "citations", "funders", "funding"]:
        with open(f"data/raw/{filename}.csv", 'r', encoding='utf-8') as f:
            print(f"{filename}: {sum(1 for line in f)-1} total rows fetched")
    print()
    
def get_samples():
    for filename in ["works", "authors", "authorships", "institutions", "affiliations", "sources", "locations", "topics", "work_topics", "citations", "funders", "funding"]:
        with open(f"data/raw/{filename}.csv", 'r', encoding='utf-8') as f:
            sample = ''.join([next(f) for _ in range(1001)])
        with open(f"data/samples/{filename}.csv", 'w', encoding='utf-8') as f:
            f.write(sample)

def augment_query(table, max_rows, rowcount):
    multiply_count = (max_rows - rowcount) // rowcount
    add_count = max_rows - rowcount
    if table == 'works':
        return f'INSERT INTO works SELECT id || n, title || n, type, language, publication_date FROM works CROSS JOIN generate_series(1, {multiply_count}) AS n'
    if table == 'authors':
        return f'INSERT INTO authors SELECT id || n, name || n FROM authors CROSS JOIN generate_series(1, {multiply_count}) AS n'
    if table == 'sources':
        return f'INSERT INTO sources SELECT id || n, name || n, type FROM sources CROSS JOIN generate_series(1, {multiply_count}) AS n'
    if table == 'institutions':
        return f'INSERT INTO institutions SELECT id || n, name || n, type FROM institutions CROSS JOIN generate_series(1, {multiply_count}) AS n'
    if table == 'funders':
        return f'INSERT INTO funders SELECT id || n, name || n FROM funders CROSS JOIN generate_series(1, {multiply_count}) AS n'
    if table == 'topics':
        return f'INSERT INTO topics SELECT id || n, name || n, subfield FROM topics CROSS JOIN generate_series(1, {multiply_count}) AS n'
    if table == 'authorships':
        return f"INSERT INTO authorships SELECT w.id, a.id, 'first', random()>0.5 FROM (SELECT id, row_number() OVER () AS rn FROM works) w JOIN (SELECT id, row_number() OVER () as rn FROM (SELECT id FROM authors ORDER BY random()) q) a USING (rn) WHERE NOT EXISTS (SELECT 1 FROM authorships existing WHERE existing.work_id = w.id AND existing.author_id = a.id) LIMIT {add_count}"
    if table == 'affiliations':
        return f"INSERT INTO affiliations SELECT w.id, i.id FROM (SELECT id, row_number() OVER () AS rn FROM works) w JOIN (SELECT id, row_number() OVER () as rn FROM (SELECT id FROM institutions ORDER BY random()) q) i USING (rn) WHERE NOT EXISTS (SELECT 1 FROM affiliations existing WHERE existing.work_id = w.id AND existing.institution_id = i.id)  LIMIT {add_count}"
    if table == 'locations':
        return f"INSERT INTO locations SELECT w.id, s.id, random()>0.5, random()>0.5 FROM (SELECT id, row_number() OVER () AS rn FROM works) w JOIN (SELECT id, row_number() OVER () as rn FROM (SELECT id FROM sources ORDER BY random()) q) s USING (rn)  WHERE NOT EXISTS (SELECT 1 FROM locations existing WHERE existing.work_id = w.id AND existing.source_id = s.id)  LIMIT {add_count}"
    if table == 'work_topics':
        return f"INSERT INTO work_topics SELECT w.id, t.id, random() FROM (SELECT id, row_number() OVER () AS rn FROM works) w JOIN (SELECT id, row_number() OVER () as rn FROM (SELECT id FROM topics ORDER BY random()) q) t USING (rn)  WHERE NOT EXISTS (SELECT 1 FROM work_topics existing WHERE existing.work_id = w.id AND existing.topic_id = t.id)  LIMIT {add_count}"
    if table == 'citations':
        return f"INSERT INTO citations SELECT w.id, r.id FROM (SELECT id, row_number() OVER () AS rn FROM works) w JOIN (SELECT id, row_number() OVER () as rn FROM (SELECT id FROM works ORDER BY random()) q) r USING (rn) WHERE NOT EXISTS (SELECT 1 FROM citations existing WHERE existing.work_id = w.id AND existing.reference_id = r.id) AND w.id <> r.id  LIMIT {add_count}"
    if table == 'funding':
        return f"INSERT INTO funding SELECT w.id, f.id FROM (SELECT id, row_number() OVER () AS rn FROM works) w JOIN (SELECT id, row_number() OVER () as rn FROM (SELECT id FROM funders ORDER BY random()) q) f USING (rn) WHERE NOT EXISTS (SELECT 1 FROM funding existing WHERE existing.work_id = w.id AND existing.funder_id = f.id)  LIMIT {add_count}"
    

if __name__ == "__main__":
    max_rows = int(os.environ.get("MAX_ROWS"))
    if "--no_fetch" not in sys.argv:
        fetch_data(max_rows)
        get_samples()
    
    with open("./schema.sql") as f:
        schema = f.read()
    url = os.environ.get("DATABASE_URL")
    with psycopg.connect(url) as conn:
        conn.execute(schema)
        conn.execute('SET client_encoding TO UTF8')        
        for table in ["works", "citations", "authors", "authorships", "institutions", "affiliations", "sources", "locations", "topics", "work_topics", "funders", "funding"]:
            rowcount = 0
            with open(f"data/raw/{table}.csv", 'r', encoding='utf-8') as f:
                conn.execute(f'CREATE TEMP TABLE tmp_{table} ON COMMIT DROP AS SELECT * FROM {table} WITH NO DATA')
                with conn.cursor().copy(f"COPY tmp_{table} FROM STDIN WITH (FORMAT csv, HEADER)") as copy:
                    for line in f:
                        copy.write(line)
                with conn.cursor() as cur:
                    cur.execute(f'INSERT INTO {table} SELECT * FROM tmp_{table} ON CONFLICT DO NOTHING')
                    rowcount = cur.rowcount

            if rowcount < max_rows and "--no_augment" not in sys.argv:
                with conn.cursor() as cur:
                    cur.execute(augment_query(table, max_rows, rowcount))
                    print(f'{rowcount} + {cur.rowcount} rows inserted into table {table}')
            else:
                print(f'{rowcount} rows inserted into table {table}')

    