# Data dictionary (database: data/freshworks.db, SQLite; MySQL schema in database/schema_mysql.sql)

| Table | What it holds | Key columns |
|---|---|---|
| company | One row: Freshworks profile | name, ticker, founded, hq, industry, domain, employees, customers, ipo |
| social_links | Official social profiles | platform, url |
| people | Executives, board, founders | name, title, group_name, background, summary, joined_year, education, source, bg_missing |
| person_previous_companies | One row per previous employer | person_id -> people.id, company_name |
| products | Product catalogue | name, category |
| locations | Offices from official contact pages | name, type, country, region |
| investors | Investors | name, notes |
| acquisitions | Companies acquired | name, acquired_on, area, source |
| funding_rounds | Funding history | year, round, amount_usd_m |
| relationships | Graph edges (invested_in, acquired, co_founded, board_member, executive_at, previously_at) | source_entity, relation, target_entity, detail |
| meta | Scrape time, AI verification counts | key, value |

Flat exports: people.csv, network.csv, products.csv, freshworks.json, missing_report.csv.
