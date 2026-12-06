PRAGMA foreign_keys = ON;
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE company (id INTEGER PRIMARY KEY, name TEXT NOT NULL, ticker TEXT, founded TEXT, hq TEXT, origin TEXT, website TEXT,
  industry TEXT, domain TEXT, employees TEXT, customers TEXT, ipo TEXT);
CREATE TABLE social_links (id INTEGER PRIMARY KEY, platform TEXT NOT NULL, url TEXT NOT NULL);
CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, title TEXT NOT NULL, group_name TEXT NOT NULL,
  background TEXT, summary TEXT, joined_year INTEGER, education TEXT, source TEXT, linkedin_search TEXT,
  bg_missing INTEGER NOT NULL DEFAULT 0, missing_fields TEXT);
CREATE TABLE person_previous_companies (id INTEGER PRIMARY KEY, person_id INTEGER NOT NULL REFERENCES people(id), company_name TEXT NOT NULL);
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL);
CREATE TABLE locations (id INTEGER PRIMARY KEY, name TEXT NOT NULL, type TEXT, country VARCHAR(60), region VARCHAR(40));
CREATE TABLE investors (id INTEGER PRIMARY KEY, name TEXT NOT NULL, notes TEXT);
CREATE TABLE acquisitions (id INTEGER PRIMARY KEY, name TEXT NOT NULL, acquired_on TEXT, area TEXT, source TEXT);
CREATE TABLE funding_rounds (id INTEGER PRIMARY KEY, year INTEGER NOT NULL, round TEXT, amount_usd_m REAL);
CREATE TABLE relationships (id INTEGER PRIMARY KEY, source_entity TEXT NOT NULL, relation TEXT NOT NULL, target_entity TEXT NOT NULL, detail TEXT);
CREATE INDEX idx_people_group ON people(group_name);
CREATE INDEX idx_rel_source ON relationships(source_entity);
