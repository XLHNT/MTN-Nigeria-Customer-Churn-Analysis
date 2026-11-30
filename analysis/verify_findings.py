"""Recompute every number in README.md from data/MTN Nigeria Customer Churn.xlsx.

Run:  pip install duckdb pandas openpyxl
      python analysis/verify_findings.py
Same logic as data/sql/MTN Churn Analysis.sql, ported to DuckDB.
"""
import pathlib
import duckdb
import pandas as pd

xlsx = pathlib.Path(__file__).resolve().parent.parent / "data" / "MTN Nigeria Customer Churn.xlsx"
raw = pd.read_excel(xlsx)
raw.columns = [c.strip().lower().replace(" ", "_") for c in raw.columns]
db = duckdb.connect()
db.register("purchases", raw)
# one row per purchase; a customer counts as churned if any of their rows says so
db.sql("""
CREATE TABLE customers AS
SELECT customer_id, ANY_VALUE(age) AS age, ANY_VALUE(state) AS state, ANY_VALUE(gender) AS gender,
       MAX(customer_tenure_in_months) AS tenure, AVG(satisfaction_rate) AS satisfaction,
       SUM(total_revenue) AS revenue, COUNT(*) AS purchase_rows,
       MAX((customer_churn_status = 'Yes')::INT) AS churned,
       ANY_VALUE(reasons_for_churn) FILTER (customer_churn_status = 'Yes') AS reason
FROM purchases GROUP BY customer_id
""")


def show(title, sql):
    print(f"\n## {title}")
    rel = db.sql(sql)
    print(" | ".join(rel.columns))
    for row in rel.fetchall():
        print(" | ".join(str(v) for v in row))


show("Grain check: rows vs customers", """
SELECT (SELECT COUNT(*) FROM purchases) AS purchase_rows,
       (SELECT COUNT(DISTINCT customer_id) FROM purchases) AS unique_customers,
       (SELECT COUNT(*) FROM (SELECT customer_id FROM purchases GROUP BY 1
                              HAVING COUNT(DISTINCT customer_churn_status) > 1)) AS customers_with_mixed_status,
       MIN(date_of_purchase)::DATE AS first_purchase, MAX(date_of_purchase)::DATE AS last_purchase
FROM purchases""")

show("Headline", """
SELECT COUNT(*) AS customers, SUM(churned) AS churned, ROUND(100*AVG(churned),1) AS churn_rate_pct,
       ROUND(SUM(revenue) FILTER (churned=1)/1e6,1) AS revenue_from_churned_m_naira,
       ROUND(100*SUM(revenue) FILTER (churned=1)/SUM(revenue),1) AS pct_revenue_from_churned
FROM customers""")

show("Churn reasons (churned customers)", """
SELECT reason, COUNT(*) AS customers, ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),1) AS pct
FROM customers WHERE churned=1 GROUP BY 1 ORDER BY 2 DESC""")

show("Reasons grouped", """
SELECT CASE WHEN reason IN ('High Call Tarriffs','Costly Data Plans','Better Offers from Competitors') THEN 'Price / competition'
            WHEN reason IN ('Poor Network','Poor Customer Service') THEN 'Service quality'
            ELSE 'Other (usage, relocation)' END AS theme,
       COUNT(*) AS customers, ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),1) AS pct
FROM customers WHERE churned=1 GROUP BY 1 ORDER BY 2 DESC""")

show("Satisfaction vs churn", """
SELECT ROUND(satisfaction) AS satisfaction, COUNT(*) AS customers, ROUND(100*AVG(churned),1) AS churn_rate_pct
FROM customers GROUP BY 1 ORDER BY 1""")

show("Tenure vs churn", """
SELECT CASE WHEN tenure <= 6 THEN '1: 0-6 mo' WHEN tenure <= 12 THEN '2: 7-12 mo'
            WHEN tenure <= 36 THEN '3: 13-36 mo' ELSE '4: 37+ mo' END AS tenure,
       COUNT(*) AS customers, ROUND(100*AVG(churned),1) AS churn_rate_pct
FROM customers GROUP BY 1 ORDER BY 1""")

show("Age vs churn", """
SELECT CASE WHEN age < 25 THEN '1: <25' WHEN age < 40 THEN '2: 25-39' WHEN age < 55 THEN '3: 40-54' ELSE '4: 55+' END AS age_band,
       COUNT(*) AS customers, ROUND(100*AVG(churned),1) AS churn_rate_pct
FROM customers GROUP BY 1 ORDER BY 1""")

show("States with highest churn (min 15 customers)", """
SELECT state, COUNT(*) AS customers, ROUND(100*AVG(churned),1) AS churn_rate_pct
FROM customers GROUP BY 1 HAVING COUNT(*) >= 15 ORDER BY 3 DESC LIMIT 5""")

show("Plans by revenue lost to churn", """
SELECT subscription_plan, COUNT(DISTINCT customer_id) AS customers,
       ROUND(100.0*COUNT(DISTINCT customer_id) FILTER (customer_churn_status='Yes')/COUNT(DISTINCT customer_id),1) AS churn_rate_pct,
       ROUND(SUM(total_revenue) FILTER (customer_churn_status='Yes')/1e6,1) AS churned_revenue_m_naira
FROM purchases GROUP BY 1 ORDER BY 4 DESC LIMIT 5""")

assert db.sql("SELECT COUNT(*) FROM customers").fetchall()[0][0] == raw["customer_id"].nunique()
print("\nself-check passed")
