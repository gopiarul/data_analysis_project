-- Q1 leadership distribution by function
SELECT group_name, COUNT(*) AS people FROM people GROUP BY group_name ORDER BY people DESC;
-- Q2 products per category
SELECT category, COUNT(*) AS products FROM products GROUP BY category ORDER BY products DESC;
-- Q3 acquisitions per year
SELECT substr(acquired_on,1,4) AS year, COUNT(*) AS deals FROM acquisitions GROUP BY year ORDER BY year;
-- Q4 total funding raised (pre-IPO rounds collected)
SELECT SUM(amount_usd_m) AS total_usd_m FROM funding_rounds;
-- Q5 which executives came from ServiceNow or Dropbox
SELECT p.name, p.title, c.company_name FROM people p JOIN person_previous_companies c ON c.person_id=p.id WHERE c.company_name IN ('ServiceNow','Dropbox');
-- Q6 everything directly connected to Freshworks
SELECT relation, COUNT(*) AS n FROM relationships WHERE source_entity='Freshworks' OR target_entity='Freshworks' GROUP BY relation;
-- Q7 profiles that still need a verified background
SELECT name, title FROM people WHERE bg_missing=1 ORDER BY group_name;
