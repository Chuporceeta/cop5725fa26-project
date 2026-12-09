import os
import re

import psycopg
import pandas as pd
import streamlit as st
import altair as alt

DATABASE_URL = os.getenv("DATABASE_URL", "")

@st.cache_data(ttl=300, show_spinner=False)
def query(sql, params=None):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute('SET client_encoding TO UTF8')
        with conn.cursor() as cur:
            cur.execute(sql, params)

            if cur.description is None:
                return pd.DataFrame()

            columns = [col.name for col in cur.description]
            rows = cur.fetchall()

    return pd.DataFrame(rows, columns=columns)


def load(sql, params={}):
    with st.spinner("Loading data...", show_time=True):
        return query(sql, params)


def get_options(sql):
    df = load(sql)
    if df.empty:
        return []
    return df.iloc[:, 0].dropna().tolist()


if __name__ == '__main__':
    st.set_page_config(page_title="PsychDash", layout="wide")
    st.sidebar.header("PsychDash")
    st.sidebar.subheader("COP 5725 Final Project")
    page = st.sidebar.radio("Navigation", ["Overview", "Library of Works", "Research Topics", "Author Explorer", "Reading Recommendations"])

    if page == "Overview":
        st.title("Database Overview")

        stats = load("""
            SELECT (SELECT COUNT(*) FROM works) AS works, 
                   (SELECT COUNT(*) FROM authors) AS authors,
                   (SELECT COUNT(*) FROM topics) AS topics,
                   (SELECT COUNT(*) FROM institutions) AS institutions,
                   (SELECT COUNT(*) FROM funders) AS funders
        """)
        if not stats.empty:
            a, b, c, d, e = st.columns(5)
            a.metric("Total Works", stats["works"][0])
            b.metric("Total Authors", stats["authors"][0])
            c.metric("Total Research Topics", stats["topics"][0])
            d.metric("Total Institutions", stats["institutions"][0])
            e.metric("Total Funders", stats["funders"][0])

        st.subheader("Publications by Year")
        publications = load("""
            WITH counts AS (
                SELECT EXTRACT(YEAR FROM publication_date) as publication_year, count(*) as num_works
                FROM works
                GROUP BY publication_year
            )
            SELECT publication_year, num_works, 
                   SUM(num_works) OVER (ORDER BY publication_year ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)::INT as running_total
            FROM counts
        """)
        st.area_chart(publications, x="publication_year", y=("running_total", "num_works"),
                      x_label="Year", y_label="Number of Works")
        st.markdown(
            """<p style='margin-top: -25px; font-size: 14px; color: gray;'>
                Query from Project 2: a01-running-totals.sql
            </p>""",
            unsafe_allow_html=True
        )
        st.subheader("Authorship by Year")
        authors = load("""
            WITH author_counts AS (
                SELECT COUNT(a.work_id) AS cnt, EXTRACT(YEAR FROM w.publication_date) as publication_year
                FROM works w
                JOIN authorships a ON a.work_id = w.id
                GROUP BY w.id
            ), all_years AS (
                SELECT generate_series(MIN(publication_year)::INT, MAX(publication_year)::INT) AS year
                FROM author_counts
            ), yearly_avgs AS (
                SELECT y.year, COALESCE(AVG(cnt), 0) AS avg_cnt
                FROM all_years y
                LEFT JOIN author_counts c ON y.year = c.publication_year
                GROUP BY y.year
            )
            SELECT year::INT, avg_cnt::FLOAT, avg_cnt - LAG(avg_cnt) OVER (ORDER BY year)::FLOAT as yearly_change
            FROM yearly_avgs
            ORDER BY year
        """)
        bars = alt.Chart(authors).mark_bar().encode(
            x=alt.X("year:Q", title="Year"),
            y=alt.Y("yearly_change:Q"),
            color=alt.condition(
                alt.datum.yearly_change >= 0,
                alt.value("green"),
                alt.value("red")
            ),
            tooltip=["year:Q", "yearly_change:Q"]
        )
        line = alt.Chart(authors).mark_line().encode(
            x=alt.X("year:Q"),
            y=alt.Y("avg_cnt:Q", title="Avg Number of Authors per Work"),
            tooltip=["year:Q", "avg_cnt:Q"]
        )
        st.altair_chart(alt.layer(bars, line))
        st.markdown(
            """<p style='margin-top: -25px; font-size: 14px; color: gray;'>
                Line = Yearly Avg, Bar = Yearly Change <br>
                Query from Project 2: a03-period-over-period.sql
            </p>""",
            unsafe_allow_html=True
        )

    elif page == "Library of Works":
        st.title("Library of Scholarly Works")

        col1, col2, col3 = st.columns(3)

        types = get_options("SELECT DISTINCT type FROM works ORDER BY type")
        type = col1.selectbox("Work Type", ["All"] + types)

        languages = get_options("SELECT DISTINCT language FROM works ORDER BY language")
        language = col2.selectbox("Language", ["All"] + languages)

        years = get_options("SELECT DISTINCT EXTRACT(YEAR FROM publication_date)::INT AS year FROM works ORDER BY year")
        year = col3.selectbox("Publication Year", ["All"] + years)

        search = st.text_input("Search by title")

        params = {}
        conditions = ["1=1"]

        if type != "All":
            conditions.append("type = %(work_type)s")
            params["work_type"] = type

        if language != "All":
            conditions.append("language = %(language)s")
            params["language"] = language

        if year != "All":
            conditions.append("EXTRACT(YEAR FROM publication_date) = %(year)s")
            params["year"] = year

        if search:
            conditions.append("title ILIKE %(search)s")
            params["search"] = f"%{search}%"

        filter = " AND ".join(conditions)

        num_works = load(f"SELECT COUNT(*) FROM works WHERE {filter}", params)["count"][0]

        works = load(f"""
            SELECT *
            FROM works
            WHERE {filter}
            ORDER BY title
            LIMIT 500
        """, params)

        st.write(f"Found {num_works} works{" (showing 500)" if num_works > 500 else ""}")

        st.dataframe(works, hide_index=True)

        if not works.empty:
            st.divider()
            st.header("Explore a Work")

            selected = st.selectbox(
                "Select a work to explore",
                works["id"].tolist(),
                format_func=lambda x: works.loc[works.id == x, "title"].iloc[0]
            )

            st.subheader("Authors")
            authors = load("""
                SELECT a.id, a.name, au.author_position, au.is_corresponding
                FROM authors a
                JOIN authorships au ON au.work_id = %(id)s AND au.author_id = a.id
                ORDER BY a.name
            """, {"id": selected})
            st.dataframe(authors)

            st.subheader("Topics")
            topics = load("""
                SELECT wt.score, t.id, t.name, t.subfield
                FROM topics t 
                JOIN work_topics wt ON wt.work_id = %(id)s AND wt.topic_id = t.id
                ORDER BY wt.score DESC
            """, {"id": selected})
            st.dataframe(topics, hide_index=True)

            st.subheader("References")
            references = load("""
                SELECT r.*
                FROM citations c
                JOIN works r ON r.id = c.reference_id
                WHERE c.work_id = %(id)s
            """, {"id": selected})
            st.dataframe(references)

            st.subheader("Affiliated Institutions")
            institutions = load("""
                SELECT i.id, i.name
                FROM institutions i
                JOIN affiliations a ON a.work_id = %(id)s AND a.institution_id = i.id
                ORDER BY i.name
            """, {"id": selected})
            st.dataframe(institutions)

            st.subheader("Funders")
            funders = load("""
                SELECT f.id, f.name
                FROM funders f
                JOIN funding fd ON fd.work_id = %(id)s AND fd.funder_id = f.id
                ORDER BY f.name
            """, {"id": selected})
            st.dataframe(funders)

            st.subheader("Locations")
            locations = load("""
                SELECT s.id, s.name, s.type, l.is_oa, l.is_published
                FROM sources s
                JOIN locations l ON l.work_id = %(id)s AND l.source_id = s.id
                ORDER BY s.name
            """, {"id": selected})
            st.dataframe(locations)

    elif page == "Research Topics":
        st.title("Research Topics")

        subfields = get_options("SELECT DISTINCT subfield FROM topics ORDER BY subfield")
        subfield = st.selectbox(
            "Subfield",
            ["All"] + subfields
        )

        params = {}
        filter = "1=1"

        if subfield != "All":
            filter = "subfield = %(subfield)s"
            params["subfield"] = subfield

        topics = load(f"""
            SELECT t.*, COUNT(*) AS num_works
            FROM work_topics wt
            JOIN topics t ON wt.topic_id = t.id
            WHERE {filter}
            GROUP BY t.id
            ORDER BY num_works DESC
            LIMIT 500
        """, params)

        st.dataframe(topics, hide_index=True)

        selected = st.selectbox(
            "Select a topic to explore",
            topics["id"].tolist(),
            format_func=lambda x: topics.loc[topics.id == x, "name"].iloc[0]
        )

        st.write(f"Works in '{topics.loc[topics.id == selected, "name"].iloc[0]}', ordered by in-topic citations:")
        top_work = load(f"""
            WITH counts AS (
                SELECT t.id AS topic_id, t.name AS topic, w.id AS work_id, w.title AS work, COUNT(*) AS citation_count
                FROM topics t
                JOIN work_topics wt ON t.id = wt.topic_id
                JOIN works w ON w.id = wt.work_id
                JOIN citations c ON wt.work_id = c.reference_id
                JOIN work_topics wt2 ON wt2.work_id = c.work_id
                WHERE t.id = wt2.topic_id AND t.id = %(id)s
                GROUP BY (t.id, w.id)
            )
            SELECT work_id, work, citation_count AS num_in_topic_citations
            FROM counts
            ORDER BY citation_count DESC;
        """, {'id': selected})
        st.dataframe(top_work, hide_index=True)
        st.markdown(
            """<p style='margin-top: -15px; font-size: 14px; color: gray;'>
                Query edited from Project 1: q08.sql
            </p>""",
            unsafe_allow_html=True
        )

    elif page == "Author Explorer":
        st.title("Author Explorer")

        max_works = load("SELECT MAX(cnt) AS m FROM (SELECT COUNT(DISTINCT work_id) as cnt FROM authorships GROUP BY author_id) c")['m'][0]
        num_works = st.slider("Minimum Number of Publications", min_value=0, max_value=max_works, value=1)

        col1, col2 = st.columns(2)

        search_author = col1.text_input("Search by name")
        params = {"num_works": num_works}
        filter = "1=1"
        if search_author != "":
            filter +=" AND a.name ILIKE %(author)s"
            params["author"] = f'%{search_author}%'


        authors = load(f"""
            SELECT a.id, a.name, COUNT(DISTINCT au.work_id) AS num_publications
            FROM authors a
            LEFT JOIN authorships au ON a.id = au.author_id
            WHERE {filter}
            GROUP BY a.id
            HAVING COUNT(DISTINCT au.work_id) >= %(num_works)s
            ORDER BY a.name
        """, params)
        st.dataframe(authors, hide_index=True)

        if search_author == "":
            st.stop()

        author_id = col2.selectbox(
            "Choose Author",
            authors["id"].tolist(),
            format_func=lambda x: (
                authors.loc[authors.id == x, "name"].iloc[0]
            )
        )

        author = load("""
            SELECT a.id, a.name, count(DISTINCT wt.topic_id) AS num_topics, count(DISTINCT wt.work_id) AS num_publications
            FROM authorships au
            JOIN work_topics wt USING (work_id)
            JOIN authors a ON au.author_id = a.id
            WHERE a.id = %(id)s
            GROUP BY a.id
        """, {"id": author_id})

        st.header(author["name"][0])
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Publications", author["num_publications"][0])
        col1.markdown(
            """<p style='margin-top: -25px; font-size: 14px; color: gray;'>
                q03.sql
            </p>""",
            unsafe_allow_html=True
        )
        self_references = load("""
            SELECT COALESCE(
                (SELECT COUNT(*)
                FROM authors a
                LEFT JOIN authorships au1 ON a.id = au1.author_id
                LEFT JOIN citations c ON au1.work_id = c.work_id
                LEFT JOIN authorships au2 ON au2.work_id = c.reference_id
                WHERE a.id = au2.author_id AND a.id = %(id)s
                GROUP BY a.id),
            0) AS cnt
        """, {"id": author_id})
        col2.metric("Self References", self_references["cnt"][0])
        col2.markdown(
            """<p style='margin-top: -25px; font-size: 14px; color: gray;'>
                q06.sql
            </p>""",
            unsafe_allow_html=True
        )
        st.subheader("Publication History")
        publications = load("""
            SELECT
                w.id,
                w.title,
                w.type,
                w.publication_date
            FROM authorships au
            JOIN works w ON w.id = au.work_id
            WHERE au.author_id = %(id)s
            ORDER BY w.publication_date DESC NULLS LAST
        """, {"id": author_id})
        col3.metric("Total Research Topics", author["num_topics"][0])
        col3.markdown(
            """<p style='margin-top: -25px; font-size: 14px; color: gray;'>
                q03.sql
            </p>""",
            unsafe_allow_html=True
        )
        st.dataframe(publications, hide_index=True)

        st.subheader("Research History")
        topics = load("""
            SELECT t.id, t.name as topic, COUNT(*) AS num_works
            FROM topics t
            JOIN work_topics wt ON wt.topic_id = t.id
            JOIN authorships au ON au.work_id = wt.work_id
            WHERE au.author_id = %(id)s
            GROUP BY t.id
        """, {"id": author_id})
        st.dataframe(topics, hide_index=True)

        st.subheader("Collaboration History")
        collaborators = load("""
            SELECT a.name AS collaborator, COUNT(DISTINCT au2.work_id) AS num_shared_works
            FROM authorships au1
            JOIN authorships au2 ON au1.work_id = au2.work_id
            JOIN authors a ON a.id = au2.author_id
            WHERE au1.author_id = %(id)s AND au2.author_id != %(id)s
            GROUP BY a.name
            ORDER BY num_shared_works DESC
        """, {"id": author_id})
        col4.metric("Total Collaborators", len(collaborators))
        st.dataframe(collaborators, hide_index=True)

    elif page == "Reading Recommendations":
        st.title("Reading Recommendations")

        subfields = get_options("SELECT DISTINCT subfield FROM topics ORDER BY subfield")

        col1, col2 = st.columns(2)
        subfield1 = col1.selectbox('Subfield 1', subfields, key="subfield1")
        topics1 = load("SELECT * FROM topics WHERE subfield = %(subfield)s", {"subfield": subfield1})
        selected1 = col2.selectbox(
            "Topic 1", topics1["id"].tolist(), key='id1',
            format_func=lambda x: topics1.loc[topics1.id == x, "name"].iloc[0]
        )

        col1, col2 = st.columns(2)
        subfield2 = col1.selectbox('Subfield 2', subfields, key="subfield2")
        topics2 = load("SELECT * FROM topics WHERE subfield = %(subfield)s", {"subfield": subfield2})
        selected2 = col2.selectbox(
            "Topic 2", topics2["id"].tolist(), key='id2',
            format_func=lambda x: topics2.loc[topics2.id == x, "name"].iloc[0]
        )

        score = st.slider("Score Percentile", min_value=0.0, max_value=1.0, value=0.9)

        if not st.button('Load recommendations'):
            st.stop()

        st.subheader("Recommended Works")
        recommendations = load("""
            WITH topic_pairs AS (
                SELECT %(id1)s::TEXT AS topic1_id, %(id2)s::TEXT AS topic2_id
            ), relevant_works AS (
                SELECT tp.topic1_id, tp.topic2_id, wt1.work_id, wt1.score AS score1, wt2.score AS score2,
                       cume_dist() OVER (PARTITION BY (tp.topic1_id, tp.topic2_id) ORDER BY (wt1.score+wt2.score)/2 DESC) AS score_cdf
                FROM topic_pairs tp
                JOIN work_topics wt1 ON wt1.topic_id = tp.topic1_id
                JOIN work_topics wt2 ON wt1.work_id = wt2.work_id AND wt2.topic_id = tp.topic2_id
            ), citation_counts AS (
                SELECT w.id, count(*) as num_citations
                FROM works w
                JOIN citations c ON c.reference_id = w.id
                GROUP BY w.id
            ), citation_author_counts AS (
                SELECT w.id, MAX(num_citations) as num_citations, COUNT(DISTINCT a.author_id) as num_authors
                FROM citation_counts w
                JOIN authorships a ON w.id = a.work_id
                GROUP BY w.id
            )
            SELECT w.title, rw.score1, rw.score2, c.num_citations, c.num_authors
            FROM relevant_works rw
            JOIN works w ON rw.work_id = w.id
            JOIN topics t1 ON rw.topic1_id = t1.id
            JOIN topics t2 ON rw.topic2_id = t2.id
            JOIN citation_author_counts c ON rw.work_id = c.id
            WHERE rw.score_cdf > %(score)s
            ORDER BY t1.id, t2.id, rw.score1 DESC, rw.score2 DESC, c.num_citations DESC, c.num_authors DESC
        """, {"id1": selected1, "id2": selected2, "score": score})
        st.dataframe(recommendations, hide_index=True)
        st.markdown(
            """<p style='margin-top: -15px; font-size: 14px; color: gray;'>
                Query edited from Project 2: a06-cte-pipeline.sql
            </p>""",
            unsafe_allow_html=True
        )
