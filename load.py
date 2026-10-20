import os
import sys
import psycopg
import json
import urllib.request
import pandas as pd


def fetch_data():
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


        with urllib.request.urlopen(WORKS % i) as response:
            loaded = json.load(response)

            for work in loaded["results"]:
                process(work)
                                
                with urllib.request.urlopen(CITATIONS % work['id'][21:]) as response:
                    for reference in json.load(response)['results']:
                        process(reference)
                        references.append({"work_id":work["id"], "reference_id":reference['id']})
                        num_references += 1
                        print(f'\rProgress: {progress}/{loaded["meta"]["count"]} works fetched + {num_references} referenced works', end='', flush=True)
                progress += 1
                print(f'\rProgress: {progress}/{loaded["meta"]["count"]} works fetched + {num_references} referenced works', end='', flush=True)


        pd.DataFrame(works).to_csv("data/raw/works.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(authors).to_csv("data/raw/authors.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(authorships).to_csv("data/raw/authorships.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(institutions).to_csv("data/raw/institutions.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(affiliations).to_csv("data/raw/affiliations.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(sources).to_csv("data/raw/sources.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(locations).to_csv("data/raw/locations.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(topics).to_csv("data/raw/topics.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(work_topics).to_csv("data/raw/work_topics.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(references).to_csv("data/raw/citations.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(funders).to_csv("data/raw/funders.csv", mode='a',index=False,header=write_header)
        pd.DataFrame(funding).to_csv("data/raw/funding.csv", mode='a',index=False,header=write_header)
        write_header = False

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

if __name__ == "__main__":
    if "--no_fetch" not in sys.argv:
        fetch_data()
        get_samples()
    
    with open("./schema.sql") as f:
        schema = f.read()
    url = os.environ.get("DATABASE_URL")
    with psycopg.connect(url) as conn:
        conn.execute(schema)
        conn.execute('SET client_encoding TO UTF8')        
        for table in ["works", "authors", "authorships", "institutions", "affiliations", "sources", "locations", "topics", "work_topics", "citations", "funders", "funding"]:
            with open(f"data/raw/{table}.csv", 'r', encoding='utf-8') as f:
                conn.execute(f'CREATE TEMP TABLE tmp_{table} ON COMMIT DROP AS SELECT * FROM {table} WITH NO DATA')
                with conn.cursor().copy(f"COPY tmp_{table} FROM STDIN WITH (FORMAT csv, HEADER)") as copy:
                    for line in f:
                        copy.write(line)
                with conn.cursor() as cur:
                    cur.execute(f'INSERT INTO {table} SELECT * FROM tmp_{table} ON CONFLICT DO NOTHING')
                    print(f'{cur.rowcount} rows inserted into table {table}')
