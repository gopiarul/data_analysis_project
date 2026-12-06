CREATE DATABASE IF NOT EXISTS freshworks_intel; USE freshworks_intel;

CREATE TABLE meta (`key` VARCHAR(100) PRIMARY KEY, `value` TEXT);
CREATE TABLE company (id INT AUTO_INCREMENT PRIMARY KEY, name TEXT NOT NULL, ticker TEXT, founded TEXT, hq TEXT, origin TEXT, website TEXT,
  industry TEXT, domain TEXT, employees TEXT, customers TEXT, ipo TEXT);
CREATE TABLE social_links (id INT AUTO_INCREMENT PRIMARY KEY, platform TEXT NOT NULL, url TEXT NOT NULL);
CREATE TABLE people (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(150) NOT NULL UNIQUE, title TEXT NOT NULL, group_name VARCHAR(60) NOT NULL,
  background TEXT, summary TEXT, joined_year INT, education TEXT, source TEXT, linkedin_search TEXT,
  bg_missing TINYINT NOT NULL DEFAULT 0, missing_fields TEXT);
CREATE TABLE person_previous_companies (id INT AUTO_INCREMENT PRIMARY KEY, person_id INT NOT NULL REFERENCES people(id), company_name TEXT NOT NULL);
CREATE TABLE products (id INT AUTO_INCREMENT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL);
CREATE TABLE locations (id INT AUTO_INCREMENT PRIMARY KEY, name TEXT NOT NULL, type TEXT, country VARCHAR(60), region VARCHAR(40));
CREATE TABLE investors (id INT AUTO_INCREMENT PRIMARY KEY, name TEXT NOT NULL, notes TEXT);
CREATE TABLE acquisitions (id INT AUTO_INCREMENT PRIMARY KEY, name TEXT NOT NULL, acquired_on TEXT, area TEXT, source TEXT);
CREATE TABLE funding_rounds (id INT AUTO_INCREMENT PRIMARY KEY, year INT NOT NULL, round TEXT, amount_usd_m REAL);
CREATE TABLE relationships (id INT AUTO_INCREMENT PRIMARY KEY, source_entity VARCHAR(150) NOT NULL, relation TEXT NOT NULL, target_entity TEXT NOT NULL, detail TEXT);
CREATE INDEX idx_people_group ON people(group_name);
CREATE INDEX idx_rel_source ON relationships(source_entity);
